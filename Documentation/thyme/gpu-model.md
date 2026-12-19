# GPU identity properties for newer Adreno userspace

Some newer Adreno userspace drivers query `KGSL_PROP_GPU_MODEL` (0x29)
through `IOCTL_KGSL_DEVICE_GETPROPERTY`. On thyme, the previous kernel
returned ENODEV for this property while the legacy DEVICE_INFO query and
sysfs correctly identified Adreno 650. The tested userspace then reported
Adreno 730, causing the stock face BCL library to select incompatible 7xx
program binaries and abort during model initialization.

Expose GPU_MODEL as a zero-initialized 32-byte `struct kgsl_gpu_model`, and
VK_DEVICE_ID (0x2a) as a u32. Follow the matching GPU model fuse/DT child
when available, otherwise use the device DT node. Missing model strings
fall back to the existing chip-ID-derived name; missing Vulkan IDs fall
back to the chip ID. Sysfs uses the same model selection. Property discovery
and 32-bit compatibility inherit the existing property dispatch paths.

The property definitions and DT selection behavior follow the working
aptusitu build, AstideLabs/android_kernel_xiaomi_sm8250 commit
`a8adb96703d64a427c99a1456e7fbcc95ede6313`. This adaptation balances OF node
references on each query and avoids shared mutable model caches. GPU core
tables, memory allocation, firmware, command submission and Root code are
unchanged.

Before this change, an independent process reproducer on the affected
ROM returned ENODEV for both new properties. Simulating GPU_MODEL alone
as Adreno650v3 made the unmodified OpenCL driver report 650, and made the
unmodified face BCL choose and load its 6xx program successfully. Simulating
VK_DEVICE_ID alone did not fix the BCL failure. Both properties are supplied
for compatibility with the working kernel ABI.

On-device validation must query both properties without simulation or
preload wrappers, confirm correct OpenCL identity and program execution,
and check the stock face service's model initialization and actual face
authentication. Successful compilation or standalone program loading does
not establish full biometric functionality.
