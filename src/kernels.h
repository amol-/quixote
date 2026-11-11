// SPDX-License-Identifier: Apache-2.0
#pragma once
#include <memory_resource>
#include <optional>
#include <vector>
#include "expression.h"
#include "batch.h"
#include "memory.h"

namespace quixote::detail {
// Invocation-local views never escape this context-owned, budgeted scratch.
// Slots form a stack: a parent reclaims its children's slots after evaluation.
struct KernelScratch {
  explicit KernelScratch(std::pmr::memory_resource* resource) : slots(resource) {}
  struct Slot {
    explicit Slot(std::pmr::memory_resource* resource)
        : values(resource), decimals(resource), validity(resource), errors(resource) {}
    std::pmr::vector<int64_t> values;
    std::pmr::vector<Int128> decimals;
    std::pmr::vector<uint8_t> validity;
    std::pmr::vector<uint8_t> errors;
  };
  std::pmr::vector<Slot> slots;
  std::size_t next = 0;
};
struct Accumulator { uint64_t sum = 0, count = 0; };
class GroupState;

// Scratch retains initialized storage; only the returned span contains selected rows.
std::span<const uint32_t> SelectRows(KernelScratch& scratch, const BoundPlan& plan,
    std::span<const Column> input,
    uint64_t begin, uint64_t count, std::pmr::vector<uint32_t>& selection);
// nullopt means all rows; an empty selection means no rows.
using Selection = std::optional<std::span<const uint32_t>>;
Column GatherColumn(const std::shared_ptr<QueryBudget>&, const Field&, const Column&,
                    std::span<const uint32_t> selection, bool preserve_storage = false);
Batch Project(const std::shared_ptr<QueryBudget>& budget, BudgetResource* resource,
    KernelScratch& scratch, const BoundPlan& plan, std::span<const Column> input,
    uint64_t begin, uint64_t count, Selection selection, bool preserve_storage = false);
void Accumulate(KernelScratch& scratch, const BoundPlan& plan, std::span<const Column> input,
    uint64_t begin, uint64_t count, Selection selection,
    std::span<Accumulator> state, std::span<DecimalSum> decimals);
Batch Reduce(const std::shared_ptr<QueryBudget>& budget, BudgetResource* resource,
    const BoundPlan& plan, std::span<const Accumulator> state, std::span<const DecimalSum> decimals);
void AccumulateGroups(KernelScratch&, const BoundPlan&, std::span<const Column>,
    uint64_t begin, uint64_t count, Selection, GroupState&);
Batch ReduceGroups(const std::shared_ptr<QueryBudget>&, BudgetResource*,
    const BoundPlan&, const GroupState&, std::size_t begin, std::size_t count);
}  // namespace quixote::detail
