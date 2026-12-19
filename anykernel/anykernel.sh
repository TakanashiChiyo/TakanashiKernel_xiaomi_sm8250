#!/sbin/sh
# TakanashiKernel - Xiaomi Mi 10S (thyme)
# Author: TakanashiChiyo
properties() { '
kernel.string=TakanashiKernel by TakanashiChiyo
do.devicecheck=1
do.modules=0
do.systemless=0
do.cleanup=1
do.cleanuponabort=0
device.name1=thyme
supported.versions=
supported.patchlevels=
supported.vendorpatchlevels=
'; }

BLOCK=boot;
IS_SLOT_DEVICE=1;
SLOT_SELECT=active;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=0;
NO_MAGISK_CHECK=1;

. tools/ak3-core.sh;

version=$(cat "$AKHOME/VERSION") || abort "Missing kernel version";
ui_print " " "========================================";
ui_print "TakanashiKernel - Xiaomi Mi 10S";
ui_print "Author: TakanashiChiyo";
ui_print "Kernel: $version";
ui_print "Build: TakanashiChiyo@TakanashiChiyo-PC";
ui_print "Root: KernelSU v3.3.2 / 32777 (MasMasBertelur driver)";
ui_print "Device: thyme (SM8250)";
ui_print "Target: current slot $SLOT ($BLOCK)";
ui_print "========================================" " ";
case "$SLOT" in _a|_b) ;; *) abort "Invalid A/B slot; nothing was written.";; esac;
case "$BLOCK" in *boot"$SLOT") ;; *) abort "Unexpected boot partition; nothing was written.";; esac;
ui_print "Verifying kernel payload...";
(cd "$AKHOME" && sha256sum -c Image.sha256) || abort "Kernel checksum mismatch; nothing was written.";
ui_print "Reading current boot image...";
split_boot;
ui_print "Repacking boot; ramdisk and boot parameters are retained.";
ui_print "Writing kernel to current slot $SLOT only...";
flash_boot;
ui_print " " "Installation completed.";
ui_print "Author: TakanashiChiyo";
ui_print "Updated boot$SLOT only; the other slot was not changed.";
ui_print "Millet, low-brightness wake, WiFi and NFQUEUE fixes included.";
ui_print "Built-in KernelSU included; use the official KernelSU Manager.";
ui_print "Reboot to start TakanashiKernel." " ";
