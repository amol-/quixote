// Quixote configuration for the private Thrift subset on Linux and macOS.
#pragma once

// C++20 defines signed right shift as arithmetic.
#define ARITHMETIC_RIGHT_SHIFT 1
#define SIGNED_RIGHT_SHIFT_IS 1
#define HAVE_INTTYPES_H 1
#define HAVE_STDINT_H 1
#define HAVE_NETINET_IN_H 1
#define HAVE_SYS_PARAM_H 1
