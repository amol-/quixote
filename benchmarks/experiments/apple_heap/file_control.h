// Research adapter: unchanged checkpoint20 page algorithms, shared caller harness.
#include "page_scan.h"
#include <parquet/file_reader.h>
#include <numeric>

Result FileAcero(const Config& c, arrow::MemoryPool* pool,
                 arrow::internal::ThreadPool* cpu,
                 arrow::internal::ThreadPool* io_executor) {
  using namespace arrow::acero;
  using arrow::compute::call;
  using arrow::compute::field_ref;
  using arrow::compute::literal;
  const bool page = c.engine == "acero-page";
  arrow::StopSource stop;
  auto io = arrow::io::IOContext(pool, io_executor, stop.token());
  try {
    auto file = Take(arrow::io::ReadableFile::Open(c.path, pool));
    parquet::ArrowReaderProperties properties;
    properties.set_use_threads(true);
    properties.set_pre_buffer(false);
    properties.set_io_context(io);
    properties.set_batch_size(32768);
    parquet::arrow::FileReaderBuilder builder;
    Check(builder.Open(file, parquet::ReaderProperties(pool)));
    builder.memory_pool(pool)->properties(properties);
    std::shared_ptr<parquet::arrow::FileReader> reader = Take(builder.Build());
    const auto metadata = reader->parquet_reader()->metadata();
    std::vector<int> groups(metadata->num_row_groups());
    std::iota(groups.begin(), groups.end(), 0);
    std::vector<Declaration> nodes;
    if (page) {
      std::vector<std::shared_ptr<parquet::arrow::FileReader>> readers{reader};
      std::vector<std::shared_ptr<research::PageScanCounters>> counters;
      for (int64_t i = 0; i < c.contexts; ++i) {
        counters.push_back(std::make_shared<research::PageScanCounters>());
        if (i == 0) continue;
        parquet::arrow::FileReaderBuilder next;
        Check(next.Open(file, parquet::ReaderProperties(pool), metadata));
        next.memory_pool(pool)->properties(properties);
        readers.push_back(Take(next.Build()));
      }
      auto generator = Take(research::MakePageScan(std::move(readers), groups, cpu, io,
          {32768, 32768, true, {}, 0}, research::PageMode::Borrowed, 512, counters));
      nodes.emplace_back("source", SourceNodeOptions(research::PagePartialSchema(),
                                                   std::move(generator)));
    } else {
      std::shared_ptr<arrow::Schema> schema;
      Check(reader->GetSchema(&schema));
      auto generator = Take(reader->GetRecordBatchGenerator(reader, groups, {0, 1}, cpu, 1048576));
      nodes.emplace_back("source", SourceNodeOptions(
          arrow::schema({schema->field(0), schema->field(1)}),
          [generator = std::move(generator)]() mutable {
            return generator().Then([](const std::shared_ptr<arrow::RecordBatch>& batch)
                -> std::optional<arrow::compute::ExecBatch> {
              if (!batch) return std::nullopt;
              return arrow::compute::ExecBatch(*batch);
            });
          }, arrow::compute::Ordering::Implicit()));
      nodes.emplace_back("filter", FilterNodeOptions(call("less", {field_ref("x"), literal(int64_t{512})})));
      nodes.emplace_back("project", ProjectNodeOptions({call("add", {field_ref("x"), field_ref("y")})}, {"value"}));
    }
    if (c.mode == "sum") nodes.emplace_back("aggregate", AggregateNodeOptions(
        {arrow::compute::Aggregate("sum", arrow::FieldRef("value"), "value")}));
    arrow::compute::ExecContext context(pool, cpu);
    return Take(DeclarationToTableAsync(Declaration::Sequence(std::move(nodes)), context).result());
  } catch (...) {
    stop.RequestStop();
    cpu->WaitForIdle(); io_executor->WaitForIdle(); cpu->WaitForIdle();
    throw;
  }
}
