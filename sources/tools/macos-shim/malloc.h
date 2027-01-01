// What the map compilers (SDHLT) expect from Linux and macOS does not have: malloc.h and finite().
// strupr and strlwr come from their own cmdlib.
#pragma once
#include <alloca.h>
#include <stdlib.h>
#define finite(x) __builtin_isfinite(x)

// Shifts by 32 and more: undefined in C, and clang on ARM makes use of that. The light packing in RAD counts on them.
static inline unsigned int shimLeft(unsigned int v, unsigned int n) { return n > 31 ? 0 : v << n; }
static inline unsigned int shimRight(unsigned int v, unsigned int n) { return n > 31 ? 0 : v >> n; }
