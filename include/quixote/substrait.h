// SPDX-License-Identifier: MIT
#pragma once
#include <functional>
#include <string_view>

#include "quixote/query.h"

namespace substrait {
class Plan;
}

namespace quixote {

// Resolve named reads during import; the returned query remains lazy.
QUIXOTE_EXPORT Query ImportSubstrait(const ::substrait::Plan& plan,
                                    const std::function<Query(std::string_view)>& resolve_table);

}  // namespace quixote
