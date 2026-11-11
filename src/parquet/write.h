// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "quixote/parquet.h"
#include "sink.h"
#include "write_file.h"

namespace quixote::detail::parquet_write {
SinkExecution StartWrite(const Query&, std::shared_ptr<WriteFile>, ParquetWriteOptions, ExecutionOptions);
}  // namespace quixote::detail::parquet_write
