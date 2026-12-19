#!/bin/bash
set -euo pipefail
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
workspace=${THYME_WORKSPACE:-$(cd "$repo/../.." && pwd)}
out=${KERNEL_OUT:-$workspace/kernelsu-out}
cd "$workspace"
export LD_LIBRARY_PATH="$PWD/refs/clang15/usr/lib/x86_64-linux-gnu"
export PATH="$PWD/refs/clang15/usr/lib/llvm-15/bin:$PWD/.toolchain-shim:/home/WutzuBert/toolchains/aarch64-linux-android-4.9/bin:$PATH"
export KBUILD_BUILD_USER=TakanashiChiyo KBUILD_BUILD_HOST=TakanashiChiyo-PC
exec make -C "$repo" O="$out" ARCH=arm64 LOCALVERSION= \
 CC=clang CLANG_TRIPLE=aarch64-linux-gnu- CROSS_COMPILE=aarch64-linux-android- \
 LD=ld.lld AR=llvm-ar NM=llvm-nm OBJCOPY=llvm-objcopy OBJDUMP=llvm-objdump STRIP=llvm-strip AS=clang HOSTCC=clang \
 HOSTCFLAGS='-Wall -Wmissing-prototypes -Wstrict-prototypes -O2 -fomit-frame-pointer -std=gnu89 -fcommon' \
 KCFLAGS='-gdwarf-4 -fuse-ld=lld -Wno-unknown-warning-option -Wno-strict-prototypes -Wno-unused-but-set-variable -Wno-unused-variable -Wno-unused-const-variable -Wno-misleading-indentation -Wno-implicit-int' "$@"
