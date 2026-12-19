# Thyme KernelSU integration

## Source and scope

Kernel baseline: `4b877efb5c87` on takanashi-a17 (Linux 4.19.325).
Driver: [MasMasBertelur/KernelSU](https://github.com/MasMasBertelur/KernelSU/tree/e18fce1d1fb7ca264e00f0a83ab19eb705c12cf8),
main snapshot `e18fce1d1fb7ca264e00f0a83ab19eb705c12cf8`.
This is a downstream driver supporting the official KernelSU Manager, not
the official tiann driver. Upstream advertises Manager ABI v3.3.2 / 32777.
Use the official signed Manager APK for this version when validating.

The driver is vendored under drivers/kernelsu, so kernel builds do not
fetch a moving branch or execute the upstream setup script. Licenses and
upstream source are retained. Local adjustments are recorded in UPSTREAM.md.

## Integration

Built in via drivers/Kconfig and drivers/Makefile. The thyme defconfig enables
CONFIG_KSU, CONFIG_KSU_TAMPER_SYSCALL_TABLE, CONFIG_KSU_LSM_SECURITY_HOOKS,
and CONFIG_KSU_ENABLE_FULL_UID_CHECKS. It leaves unconditional shell root,
SUSFS, hosts redirection, and experimental branch-link hooks disabled.
The driver supplies its own syscall and LSM hooks; no manual core-kernel
hooks are added. CONFIG_KPROBES remains disabled. This keeps the existing
Millet, Binder/freezer, display, WiFi and NFQUEUE implementations intact.

## Rebuild in this workspace

The wrapper uses the previously validated Clang/LLD 15.0.7 and Android GCC
4.9 toolchain layout, and retains TakanashiChiyo@TakanashiChiyo-PC. Override
THYME_WORKSPACE and KERNEL_OUT if needed. Run from the kernel source root:

```sh
mkdir -p ../../kernelsu-out
cp arch/arm64/configs/takanashi_thyme_defconfig ../../kernelsu-out/.config
scripts/config --file ../../kernelsu-out/.config --set-str LOCALVERSION \
  "-g$(git rev-parse --short=12 HEAD)-takanashi-a17-perf"
anykernel/build-thyme.sh olddefconfig
# Generate SELinux headers before compiling the driver on a clean output tree.
anykernel/build-thyme.sh security/selinux/ -j8
anykernel/build-thyme.sh Image -j8
python3 anykernel/package.py --framework ../AnyKernel3-final \
  --image ../../kernelsu-out/arch/arm64/boot/Image \
  --out ../../device/TakanashiKernel-thyme-KernelSU-AnyKernel3.zip
```

The packager requires a clean, committed source tree, verifies the Image
release and embedded config, and includes the config and driver provenance.
AnyKernel3 retains thyme device checks, payload checksum verification,
and current-slot-only boot replacement. It preserves the existing ramdisk.

## Device validation required before release

A successful build is not proof of on-device root functionality. Validate
boot, signed Manager recognition, allow/deny enforcement, ksud startup,
module lifecycle and safe mode. Recheck Millet monitor=7, freeze/thaw,
low-brightness wake, WiFi and NFQUEUE. Save the existing boot image and use
a recoverable test boot before treating the package as a stable release.
Do not combine this test kernel with KernelPatch/FolkPatch patches.
