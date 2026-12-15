# Restore / rollback (`osborn` / Smartisan Nut Pro 2)

This is the restore runbook for the **Smartisan Nut Pro 2 (`osborn` / `OS105`)**. Always verify partition names against your unit's captured GPT (`docs/HARDWARE-OSBORN.md`).

## What you need

- Your off-device backups of `boot` (`mmcblk0p9`), `recovery` (`mmcblk0p10`), `abl` (`mmcblk0p18`), `vbmeta` (`mmcblk0p42`), `modemst1` (`mmcblk0p33`), `modemst2` (`mmcblk0p34`), `fsg` (`mmcblk0p6`), `persist` (`mmcblk0p35`), and the GPT head/tail.
- A verified stock Smartisan ROM or TWRP image for `osborn`.
- A stable USB cable and a charged battery.

## Key combinations on `osborn`

- **Power + Volume Up** = Fastboot
- **Power + Volume Down** = Recovery (iOS shim or TWRP)

## Restore Android / TWRP

1. Enter Fastboot (**Power + Volume Up**) or TWRP.
2. Verify the connection:

```bash
fastboot devices
```

3. Restore stock `boot` and `recovery` (or TWRP in `recovery`):

```bash
fastboot flash boot boot.img
fastboot flash recovery recovery.img
```

4. **Do NOT touch** `xbl`, `abl`, `fsg`, `modemst1`, `modemst2`, `persist`, or the GPT during normal rollback unless recovering from corruption with your verified backups.
5. `userdata` (`mmcblk0p49`, `46.93 GiB`) holds the HFSX iOS root. To boot Android again, format `userdata` (and `cache` / `ramdump` if required by Smartisan's `logic_data` layout) in TWRP or via `fastboot format userdata` (this erases the iOS root).
6. Boot Android once and verify baseband/IMEI, Wi-Fi, and sensors are intact.

## Restore individual partitions from TWRP

```bash
adb push backup.img /tmp/backup.img
adb shell "dd if=/tmp/backup.img of=/dev/block/bootdevice/by-name/<partition> bs=1M"
adb shell sync
```

Double-check the target partition name and byte size before running `dd`.

## Recovering from a stuck iOS boot

With `sweetkeys=0` (pre-Phase 4), hold **Power** (or **Power + Volume Up**) for 15–30 s to trigger a PMIC hardware reset into Fastboot, or **Power + Volume Down** to re-enter Recovery.
