#!/bin/bash
# Builds q3map2 (Garux/netradiant-custom) for this Mac into bin/q3map2. Needs only Apple's compiler, Homebrew's png and jpeg, cmake and ninja.
set -e
cd "$(dirname "$0")/.."; R=$PWD; N=$R/dl/netradiant-custom
[ -d $N ] || git clone --depth 1 https://github.com/Garux/netradiant-custom $N
export CXXFLAGS="-nostdinc++ -isystem $(xcrun --show-sdk-path)/usr/include/c++/v1 -Wno-error -Wno-deprecated-declarations"
B=$R/build; mkdir -p $B/assimp $B/q3map2 bin
on=""; for i in OBJ MD3 ASE MDC; do on="$on -DASSIMP_BUILD_${i}_IMPORTER=ON"; done
# A list of these is copied as a whole, which Apple's library can't do without this.
grep -q 'operator=( const mesh_t& ) = delete' $N/tools/quake3/q3map2/q3map2.h && perl -0pi -e 's/mesh_t& operator=\( const mesh_t& \) = delete;/mesh_t& operator=( const mesh_t& other ){ if( this != &other ){ std::destroy_at( this ); std::construct_at( this, other ); } return *this; }/' $N/tools/quake3/q3map2/q3map2.h
# A Mac gives a second thread half a megabyte of stack, which the light runs out of.
grep -q big_thread $N/tools/quake3/common/threads.cpp || perl -0pi -e 's/std::thread threads\[MAX_THREADS\];/big_thread threads[MAX_THREADS];/; s/threads\[i\] = std::thread\( func, i \);/threads[i] = big_thread( func, i );/; s/^/#include "big_thread.h"\n/' $N/tools/quake3/common/threads.cpp
# Its own -Werror stops at warnings of newer compilers.
grep -q 'PRIVATE -Werror' $N/libs/assimp/code/CMakeLists.txt && find $N/libs/assimp -name CMakeLists.txt -maxdepth 2 -exec perl -pi -e 's/-Werror\b//g' {} +
R1=$N/libs/assimp/code/Common/ImporterRegistry.cpp; grep -q '^#define ASSIMP_BUILD_NO_IQM' $R1 || perl -0pi -e 's/^(\xEF\xBB\xBF)?/#define ASSIMP_BUILD_NO_IQM_IMPORTER\n/' $R1
cmake -S $N/libs/assimp -B $B/assimp -GNinja -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DASSIMP_BUILD_ALL_IMPORTERS_BY_DEFAULT=OFF $on -DASSIMP_NO_EXPORT=ON \
  -DASSIMP_BUILD_TESTS=OFF -DASSIMP_BUILD_ASSIMP_TOOLS=OFF -DASSIMP_INSTALL=OFF -DASSIMP_WARNINGS_AS_ERRORS=OFF -DASSIMP_BUILD_ZLIB=OFF -DCMAKE_POLICY_VERSION_MINIMUM=3.5 > $B/assimp.log 2>&1
nice ninja -C $B/assimp -j3 >> $B/assimp.log 2>&1 & lib=$!
cat > $B/new.txt <<C
cmake_minimum_required(VERSION 3.20)
project(q3map2 C CXX)
set(CMAKE_CXX_STANDARD 20)
set(N $N)
file(GLOB S \${N}/tools/quake3/q3map2/*.cpp \${N}/tools/quake3/common/*.cpp \${N}/libs/crnlib/*.cpp \${N}/libs/ddslib/*.c \${N}/libs/ddslib/*.cpp \${N}/libs/etclib.c \${N}/libs/filematch.c \${N}/libs/l_net/l_net.c \${N}/libs/l_net/l_net_wins.c \${N}/libs/webplib/webplib.cpp)
file(GLOB_RECURSE W \${N}/libs/webplib/*.c)
list(FILTER S EXCLUDE REGEX "threads_|bspfile.cpp$")
add_executable(q3map2 \${S} \${W})
find_package(ZLIB REQUIRED)
target_include_directories(q3map2 PRIVATE $R/src/shim \${N}/tools/quake3/common \${N}/libs \${N}/include \${N}/libs/webplib /opt/homebrew/include $(xcrun --show-sdk-path)/usr/include/libxml2 \${N}/libs/assimp/include $B/assimp/include)
target_compile_definitions(q3map2 PRIVATE POSIX RADIANT_VERSION="1.6.0" RADIANT_MAJOR_VERSION="6" RADIANT_MINOR_VERSION="0" RADIANT_ABOUTMSG="" Q3MAP_VERSION="2.5.17n")
target_compile_options(q3map2 PRIVATE -include $R/src/shim/defs.h -O2 -w -fno-strict-aliasing)
target_link_libraries(q3map2 PRIVATE $B/assimp/lib/libassimp.a ZLIB::ZLIB /opt/homebrew/lib/libpng.a /opt/homebrew/lib/libjpeg.a xml2)
C
cmp -s $B/new.txt $B/q3map2/CMakeLists.txt || /bin/cp -f $B/new.txt $B/q3map2/CMakeLists.txt
cmake -S $B/q3map2 -B $B/q3map2/o -GNinja -DCMAKE_BUILD_TYPE=Release > $B/q3map2.log 2>&1
# The objects while the library is being built, then all of it.
nice ninja -k 0 -C $B/q3map2/o -j3 $(ninja -C $B/q3map2/o -t targets all | grep -oE '^[^:]+\.o(bj)?' ) >> $B/q3map2.log 2>&1 || true
wait $lib
nice ninja -k 0 -C $B/q3map2/o -j6 >> $B/q3map2.log 2>&1
/bin/cp -f $B/q3map2/o/q3map2 bin/q3map2; echo built
