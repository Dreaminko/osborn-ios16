# Build and flash (`osborn` / Smartisan Nut Pro 2)

This repository does **not** ship Apple binaries, the IPSW, the root image, the stock ROM, or prebuilt kernel artifacts. You must obtain/build them yourself.

## Prerequisites

- A GitHub account with `gh` authenticated (CI builds `kernel.development.lavender` on `macos-15-intel`).
- An iPhone X (`D22AP`) iOS 16.7.16 (`20H392`) IPSW, verified by SHA-256.
- Windows/Linux with `fastboot` and `adb`.
- Python 3 with `cryptography` (for `tools/sign_avb1.py` AVB 1.0 signing).
- Clang/LLD/LLVM (`clang`, `ld.lld`, `llvm-objcopy`, `llvm-readelf`, `llvm-nm`) or Docker for `shim/build.sh`.
- A **Smartisan Nut Pro 2 (`osborn`)** with unlocked bootloader/ability to flash `recovery` & `userdata`, TWRP, and verified partition backups (`boot`, `recovery`, `abl`, `modemst1/2`, `fsg`, `persist`, `vbmeta`, GPT).

## 1. Kernel

The XNU patch series lives in `xnu/patches/` (`0001`–`0760`). `.github/workflows/xnu.yml` builds `kernel.development.lavender` on `macos-15-intel`:

```bash
gh workflow run xnu.yml --ref main -f machine_config=LAVENDER
gh run list --workflow=xnu.yml
gh run watch <run-id>
gh run download <run-id> -n xnu-kernel -D xnu/out
```

Verify the kernel has no LSE/LDAPR instructions (ARMv8.0-A `-mcpu=cortex-a53`):

```bash
file xnu/out/kernel.development.lavender
llvm-objdump -d --mattr=+v8.5a xnu/out/kernel.development.lavender \
  | grep -E '\t(cas|ldadd|ldset|ldclr|swp|ldapr)' || echo "no LSE"
```

## 2. Shim (`BOARD=osborn`) & AVB 1.0 Signing

`shim/build.sh` builds the `osborn` shim using:
- `shim/board.h` (`BOARD_OSBORN`, `1080×2160`)
- `shim/loader.c` (`[0x80000000, ...)` RAM base & `[0x85600000, 0xac200000)` reserved-memory guard)
- `resources/osborn_dtb.bin` (`qcom,msm-id=<0x13d 0x0>`, `qcom,board-id=<0x1000b 0x0>`)
- `tools/mkadt.py --board osborn` (`PHYS_BASE=0xB0000000`, `MEM_SIZE=0x50000000`, `1080×2160`)

Check the kernel and DTB, build the shim, and sign with AVB 1.0:

```bash
python3 tools/check_payload.py --board osborn --kernel xnu/out/kernel.development.lavender
python3 tools/check_payload.py --board osborn --dtb resources/osborn_dtb.bin

BOARD=osborn ROOTDEV=emmcroot0 NO_DUMMY_RAMDISK=1 \
  EXTRA_CMDLINE="emmcrw=1 rootrw=1 cs_enforcement_disable=1 unentitled_ios_sim_launch=1 launchd_unsecure_cache=1 wdt=-1 wdt_test=no_user_checkin cpus=4 sweetemmc_mode=2 lavgpu=0 sweetfb_mdp=0 sweetfb_hz=30 sweetfb_stayon=1 sweetouchi2c=0 sweetkeys=0 sweetlog=0 sweetusb=3" \
  PANEL_NOCONSOLE=1 \
  CC=clang LD=ld.lld OBJCOPY=llvm-objcopy READELF=llvm-readelf NM=llvm-nm HOST_CC=clang \
  bash shim/build.sh xnu/out/kernel.development.lavender

python3 tools/sign_avb1.py -i shim/out/shim-boot.img -o osborn-signed.img --target /recovery
python3 tools/sign_avb1.py --verify-only -i osborn-signed.img
```

Verify the payload command line:

```bash
python3 tools/payload_cmdline.py --image osborn-signed.img \
  --require rd=emmcroot0 --require emmcrw=1 --require rootrw=1 \
  --require cpus=4 --require sweetemmc_mode=2
```

## 3. Root image (HFSX)

Build the `22208 MiB` iOS 16.7.16 (`20H392`) HFSX sparse image via the CI workflow (`build_userdata_image=true`) or locally via `tools/build-ios-root-linux.sh` / `bergamota/tools/mkiosroot-macos.sh` + `tools/sweet-root-tweaks.py` + `tools/fix-datamigration.sh`.

On `osborn`, `userdata` (`mmcblk0p49`) is `46.93 GiB` (`50,390,351,360` B), so the `22208 MiB` sparse image fits with plenty of headroom.

## 4. Flash

Back up `boot`, `recovery`, `abl`, `modemst1`, `modemst2`, `fsg`, `persist`, `vbmeta`, and the primary/backup GPT first. Flashing `userdata` overwrites Android data.

```bash
# 1) Flash iOS HFSX rootfs to userdata (fastboot or TWRP sparse writer)
fastboot -S 512M flash userdata ios16-root.simg

# 2) Flash AVB 1.0 signed osborn shim to recovery
fastboot flash recovery osborn-signed.img
```

Boot into iOS by powering off or running `fastboot oem reboot-recovery` and holding **Power + Volume Down** (on `osborn`, **Power + Volume Up** enters Fastboot).

## 5. Logs

Capture live UDP 5140 logs over USB CDC-NCM (`sweetusb=3`):

```powershell
powershell -ExecutionPolicy Bypass -File tools\usbnet-windows.ps1 -Log phase3-usb.log
```

Or if `sweetlog=1` was enabled, pull `SANTONILOG1` from `system` (`mmcblk0p43`) inside TWRP:

```bash
adb push tools/pull-sweetlog.sh /tmp/
adb shell sh /tmp/pull-sweetlog.sh
adb pull /tmp/sweetlog.bin sweetlog.bin
python3 tools/sweet-log.py sweetlog.bin boot.txt
```

## 6. Verification checklist

- [ ] Kernel is arm64 Mach-O with no LSE/LDAPR instructions.
- [ ] `tools/check_payload.py --board osborn` passes for both kernel and `resources/osborn_dtb.bin`.
- [ ] `tools/sign_avb1.py --verify-only` passes for the recovery shim image.
- [ ] `payload_cmdline.py` confirms `rd=emmcroot0`, `emmcrw=1`, `rootrw=1`, `cpus=4`, `sweetemmc_mode=2`.
- [ ] Partition backups (`boot`, `recovery`, `abl`, `modemst1/2`, `fsg`, `persist`, `vbmeta`, GPT) are saved off-device before touching `userdata`.
