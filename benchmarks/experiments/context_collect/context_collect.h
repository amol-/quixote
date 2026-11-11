// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "../../../src/pipeline.h"

namespace quixote::detail {
Invocation MakeContextCollect(std::shared_ptr<Input> input,
    std::shared_ptr<const BoundPlan> plan, std::shared_ptr<OutputState> output,
    std::size_t contexts);
}
