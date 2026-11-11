// SPDX-License-Identifier: Apache-2.0
#pragma once
#include <optional>
#include "quixote/batch.h"

namespace quixote::detail::parquet_scan {
class File;
enum class Codec { Uncompressed, Zstd, Unsupported };
struct ValueEncoding { uint8_t bytes; bool big_endian; };
struct ColumnRange {
  int64_t offset, length, values;
  Codec codec;
  bool external, encrypted, supported_encoding;
  void Validate(int64_t rows, int64_t footer_start) const;
};
struct RowGroup {
  int64_t rows;
  uint64_t ordinal;
  std::vector<ColumnRange> columns;
};
struct FileMetadata {
  Schema schema;
  std::vector<ValueEncoding> encodings;
  std::vector<RowGroup> groups;
  int64_t footer_start;
  uint32_t footer_bytes;
};
FileMetadata ReadMetadata(const File&, const std::optional<std::vector<std::string>>& columns);
}  // namespace quixote::detail::parquet_scan
