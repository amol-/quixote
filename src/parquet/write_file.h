// SPDX-License-Identifier: Apache-2.0
#pragma once
#include <cstddef>
#include <memory>
#include <span>
#include <string>

namespace quixote::detail::parquet_write {
// Normal methods run on the I/O executor. Cancellation is nonblocking and may
// run concurrently; destruction removes unpublished data after accepted I/O drains.
class WriteFile {
 public:
  virtual ~WriteFile() = default;
  virtual void Write(std::span<const std::byte>) = 0;
  virtual void Finish() = 0;
  virtual void RequestCancel() noexcept = 0;
};
std::shared_ptr<WriteFile> OpenWriteFile(const std::string& path, bool overwrite);
}  // namespace quixote::detail::parquet_write
