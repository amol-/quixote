// SPDX-License-Identifier: Apache-2.0
#include "quixote/error.h"

#include <utility>

namespace quixote {

EngineError::EngineError(ErrorCode code, std::string message)
    : code_(code), message_(std::move(message)) {}

ErrorCode EngineError::code() const noexcept { return code_; }

}  // namespace quixote
