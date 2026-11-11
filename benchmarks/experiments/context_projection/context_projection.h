// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "pipeline.h"

namespace quixote::detail {
Invocation MakeContextProjection(std::shared_ptr<Input> input,
    std::shared_ptr<const BoundPlan> plan, std::shared_ptr<OutputState> output,
    std::size_t contexts,
    std::shared_ptr<std::pmr::memory_resource> upstream = NewDeleteResource());
}
