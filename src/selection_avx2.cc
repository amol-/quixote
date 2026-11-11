// SPDX-License-Identifier: Apache-2.0
#include "selection_avx2.h"
#include <array>
#include <cstring>
#include <immintrin.h>

namespace quixote::detail {
namespace {
constexpr auto compact_indices = [] {
  std::array<std::array<uint32_t, 4>, 16> indices{};
  for (unsigned mask = 0; mask < 16; ++mask) {
    unsigned selected = 0;
    for (unsigned lane = 0; lane < 4; ++lane) {
      if (mask & (1U << lane)) indices[mask][selected++] = lane;
    }
  }
  return indices;
}();

template <bool Less>
uint64_t Compact(const std::byte* data, uint64_t count, int64_t value,
                 uint32_t* output) {
  uint64_t row = 0, selected = 0;
  const auto scalar = _mm256_set1_epi64x(value);
  for (; row + 4 <= count; row += 4) {
    const auto values = _mm256_loadu_si256(reinterpret_cast<const __m256i*>(data + row * 8));
    const auto flags = Less ? _mm256_cmpgt_epi64(scalar, values)
                            : _mm256_cmpeq_epi64(values, scalar);
    const auto mask = _mm256_movemask_pd(_mm256_castsi256_pd(flags));
    const auto offsets = _mm_loadu_si128(
        reinterpret_cast<const __m128i*>(compact_indices[mask].data()));
    const auto indices = _mm_add_epi32(offsets, _mm_set1_epi32(static_cast<int>(row)));
    // selected <= row, so the full store stays within the count-sized output.
    _mm_storeu_si128(reinterpret_cast<__m128i*>(output + selected), indices);
    selected += _mm_popcnt_u32(mask);
  }
  for (; row < count; ++row) {
    int64_t lane;
    std::memcpy(&lane, data + row * 8, 8);
    output[selected] = row;
    selected += Less ? lane < value : lane == value;
  }
  return selected;
}
}

uint64_t SelectInt64Avx2(const std::byte* data, uint64_t count, int64_t value,
                       bool less, uint32_t* output) {
  return less ? Compact<true>(data, count, value, output)
              : Compact<false>(data, count, value, output);
}
}
