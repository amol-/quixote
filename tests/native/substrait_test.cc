// SPDX-License-Identifier: MIT
#include <cstring>
#include <string>
#include <vector>

#include "array_fixture.h"
#include "quixote/adbc.h"
#include "quixote/runtime.h"
#include "quixote/substrait.h"
#include "runtime_factory.h"
#include "substrait/plan.pb.h"

namespace {
using namespace quixote;

::substrait::Plan FilterPlan() {
  ::substrait::Plan plan;
  plan.mutable_version()->set_minor_number(85);
  auto* urn = plan.add_extension_urns();
  urn->set_extension_urn_anchor(1);
  urn->set_urn("extension:io.substrait:functions_comparison");
  auto* function = plan.add_extensions()->mutable_extension_function();
  function->set_extension_urn_reference(1);
  function->set_function_anchor(1);
  function->set_name("gt:any_any");

  auto* root = plan.add_relations()->mutable_root();
  root->add_names("sale_id");
  root->add_names("units");
  auto* filter = root->mutable_input()->mutable_filter();
  auto* read = filter->mutable_input()->mutable_read();
  read->mutable_named_table()->add_names("sales");
  read->mutable_base_schema()->add_names("sale_id");
  read->mutable_base_schema()->add_names("units");
  auto* schema = read->mutable_base_schema()->mutable_struct_();
  schema->set_nullability(::substrait::Type::NULLABILITY_REQUIRED);
  schema->add_types()->mutable_i64()->set_nullability(::substrait::Type::NULLABILITY_NULLABLE);
  schema->add_types()->mutable_i64()->set_nullability(::substrait::Type::NULLABILITY_NULLABLE);
  auto* call = filter->mutable_condition()->mutable_scalar_function();
  call->set_function_reference(1);
  call->mutable_output_type()->mutable_bool_()->set_nullability(::substrait::Type::NULLABILITY_NULLABLE);
  auto* ref = call->add_arguments()->mutable_value()->mutable_selection();
  ref->mutable_root_reference();
  ref->mutable_direct_reference()->mutable_struct_field()->set_field(1);
  call->add_arguments()->mutable_value()->mutable_literal()->set_i64(0);
  return plan;
}

void ExplicitPlan(const ::substrait::Plan& plan) {
  Session session(MakeTestRuntime({1, 1, 4 << 20}), 4 << 20);
  const Schema schema{{{"sale_id", Type::Int64, true, {}}, {"units", Type::Int64, true, {}}}, {}};
  auto table = Table::FromBatches(schema, {FixtureBatch(schema, {{10, 11, 12, 13}, {0, 4, {}, 7}})});
  auto query = ImportSubstrait(plan, [&](std::string_view name) {
    CHECK(name == "sales");
    return session.FromTable(table);
  });
  const auto result = query.Collect();
  CHECK(Values(result) == (std::vector<Cell>{11, 13}));
  CHECK(Values(result, 1) == (std::vector<Cell>{4, 7}));
}

void AdbcPlan(const ::substrait::Plan& plan) {
  AdbcDriver driver{};
  AdbcDatabase db{};
  AdbcConnection conn{};
  AdbcStatement stmt{};
  CHECK(QuixoteAdbcDriverInit(ADBC_VERSION_1_1_0, &driver, nullptr) == ADBC_STATUS_OK);
  CHECK(driver.DatabaseNew(&db, nullptr) == ADBC_STATUS_OK);
  CHECK(driver.DatabaseInit(&db, nullptr) == ADBC_STATUS_OK);
  CHECK(driver.ConnectionNew(&conn, nullptr) == ADBC_STATUS_OK);
  CHECK(driver.ConnectionInit(&conn, &db, nullptr) == ADBC_STATUS_OK);
  CHECK(driver.StatementNew(&conn, &stmt, nullptr) == ADBC_STATUS_OK);
  CHECK(driver.StatementSetSqlQuery(&stmt, "CREATE TABLE sales (sale_id BIGINT, units BIGINT); "
      "INSERT INTO sales VALUES (10, 0), (11, 4), (12, NULL), (13, 7)", nullptr) == ADBC_STATUS_OK);
  CHECK(driver.StatementExecuteQuery(&stmt, nullptr, nullptr, nullptr) == ADBC_STATUS_OK);

  auto set_plan = [&](const std::string& bytes) {
    return driver.StatementSetSubstraitPlan(&stmt, reinterpret_cast<const uint8_t*>(bytes.data()),
                                          bytes.size(), nullptr);
  };
  CHECK(set_plan("\x80") == ADBC_STATUS_INVALID_ARGUMENT);
  auto unsupported = plan;
  unsupported.add_expected_type_urls("unsupported");
  CHECK(set_plan(unsupported.SerializeAsString()) == ADBC_STATUS_OK);
  CHECK(driver.StatementPrepare(&stmt, nullptr) == ADBC_STATUS_NOT_IMPLEMENTED);
  auto missing = plan;
  missing.mutable_relations(0)->mutable_root()->mutable_input()->mutable_filter()->mutable_input()
      ->mutable_read()->mutable_named_table()->set_names(0, "missing");
  CHECK(set_plan(missing.SerializeAsString()) == ADBC_STATUS_OK);
  CHECK(driver.StatementPrepare(&stmt, nullptr) == ADBC_STATUS_NOT_FOUND);
  CHECK(set_plan(plan.SerializeAsString()) == ADBC_STATUS_OK);
  CHECK(driver.StatementPrepare(&stmt, nullptr) == ADBC_STATUS_OK);
  ArrowSchema params{};
  CHECK(driver.StatementGetParameterSchema(&stmt, &params, nullptr) == ADBC_STATUS_OK);
  CHECK(params.n_children == 0);
  params.release(&params);
  ArrowSchema schema{};
  CHECK(driver.StatementExecuteSchema(&stmt, &schema, nullptr) == ADBC_STATUS_OK);
  CHECK(schema.n_children == 2 && std::strcmp(schema.children[1]->name, "units") == 0);
  schema.release(&schema);
  ArrowArrayStream stream{};
  CHECK(driver.StatementExecuteQuery(&stmt, &stream, nullptr, nullptr) == ADBC_STATUS_OK);
  std::vector<int64_t> ids, rows;
  for (;;) {
    ArrowArray batch{};
    CHECK(stream.get_next(&stream, &batch) == 0);
    if (!batch.release) break;
    const auto& sale_id = *batch.children[0];
    const auto* id_values = static_cast<const int64_t*>(sale_id.buffers[1]) + sale_id.offset;
    ids.insert(ids.end(), id_values, id_values + sale_id.length);
    const auto& units = *batch.children[1];
    CHECK(units.null_count == 0 && units.n_buffers == 2);
    const auto* values = static_cast<const int64_t*>(units.buffers[1]) + units.offset;
    rows.insert(rows.end(), values, values + units.length);
    batch.release(&batch);
  }
  CHECK(ids == (std::vector<int64_t>{11, 13}));
  CHECK(rows == (std::vector<int64_t>{4, 7}));
  stream.release(&stream);
  CHECK(driver.StatementSetSqlQuery(&stmt, "SELECT units FROM sales", nullptr) == ADBC_STATUS_OK);
  CHECK(driver.StatementExecuteQuery(&stmt, nullptr, nullptr, nullptr) == ADBC_STATUS_OK);
  CHECK(driver.StatementRelease(&stmt, nullptr) == ADBC_STATUS_OK);
  CHECK(driver.ConnectionRelease(&conn, nullptr) == ADBC_STATUS_OK);
  CHECK(driver.DatabaseRelease(&db, nullptr) == ADBC_STATUS_OK);
  CHECK(driver.release(&driver, nullptr) == ADBC_STATUS_OK);
}
}  // namespace

int main() {
  const auto plan = FilterPlan();
  ExplicitPlan(plan);
  AdbcPlan(plan);
}
