#!/bin/sh
# Builds the map compilers (seedee's SDHLT v1.3.1) in .cache/dl/SDHLT. Needs cmake and ninja in the PATH.
set -e
cd "$(dirname "$0")/../.."
src=.cache/dl/SDHLT
[ -d $src ] || git clone --depth 1 --branch v1.3.1 https://github.com/seedee/SDHLT.git $src
# Two log lines that clang refuses, and shifts by 32 that only x86 forgives.
git -C $src apply --check "$PWD/sources/tools/macos-shim/sdhlt.patch" 2>/dev/null && git -C $src apply "$PWD/sources/tools/macos-shim/sdhlt.patch"
flags="-O2 -fno-strict-aliasing -w -Wno-register"
if [ "$(uname)" = Darwin ]; then
  flags="$flags -I$PWD/sources/tools/macos-shim -isystem $(xcrun --show-sdk-path)/usr/include/c++/v1 -include malloc.h -DSYSTEM_POSIX -DVERSION_LINUX -DSTDC_HEADERS -DHAVE_FCNTL_H -DHAVE_PTHREAD_H -DHAVE_STDDEF_H -DHAVE_SYS_RESOURCE_H -DHAVE_SYS_STAT_H -DHAVE_SYS_TIME_H -DHAVE_UNISTD_H"
fi
cmake -S $src -B .cache/sdhlt-build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_STANDARD=17 -DCMAKE_CXX_FLAGS="$flags" >/dev/null
nice ninja -k 0 -C .cache/sdhlt-build -j4

# The viewer and route timer for compiled maps
cc -O3 -ffast-math -w -o .cache/bsptool sources/tools/bsptool.c -lm
