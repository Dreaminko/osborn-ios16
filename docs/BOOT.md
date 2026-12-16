# Boot chain, logs and recovery (`osborn`)

## Boot chain

```
Smartisan UEFI ABL (AVB 1.0 BootSignature verified)
  -> recovery partition: AVB 1.0 signed osborn shim (Power + Volume Down)
  -> shim wakes Gold 0x100 (TGran16=1), copies XNU + osborn ADT + boot args
  -> XNU 8796: [0xB0000000, 0x100000000) 1.25 GiB, GICv3, timers, 4 Gold CPUs, SDCC v5, AppleCLCD
  -> HFSX root from userdata (mmcblk0p49, rd=emmcroot0)
  -> launchd -> DataMigration -> backboardd -> SpringBoard
  -> 1080x2160 iOS 16.7.16 lock screen
```

The shim is a minimal bootloader. It prepares the Gold CPU (`TGran16=1`), checks `osborn`'s `[0x80000000, ...)` / `[0x85600000, 0xac200000)` reserved-memory constraints in `shim/loader.c`, and jumps to XNU.

## Flashing & signing the shim

1. `fastboot boot <image>` is unsupported on `osborn` ABL (`FAILED (remote: 'unknown command')`).
2. `osborn` ABL validates an **AVB 1.0 `BootSignature`** (DER ASN.1) appended to the boot/recovery image. Sign with `tools/sign_avb1.py`:

```bash
python3 tools/sign_avb1.py -i shim/out/shim-boot.img -o osborn-signed.img --target /recovery
fastboot flash recovery osborn-signed.img
```

Then power off (or run `fastboot oem reboot-recovery`) and hold **Power + Volume Down** for recovery boot. Note the key mapping on `osborn`:
- **Power + Volume Up** = Fastboot
- **Power + Volume Down** = Recovery

## Boot arguments

| Argument | Purpose |
| --- | --- |
| `rd=emmcroot0` | Root device: HFSX image in `userdata` (`mmcblk0p49`) |
| `emmcrw=1 rootrw=1` | Allow eMMC writes / read-write root |
| `cpus=4` | Four Gold A73 cores (`0x100..0x103`); `cpus=1` is the safe fallback |
| `sweetemmc_mode=2` | Enable 50 MHz 8-bit ADMA2 eMMC reads (`~38 MiB/s` on `osborn`) |
| `lavgpu=30 lavgpudelay=3 lavgpuclk=160` | Enable Adreno 512 + `LavenderGPU` IOKit service (`lavgpu=0` disables GPU; Phase 5B verified with `osborn`-signed `a512_zap`) |
| `lavinject=-` | Skip injecting missing `/usr/lib/sweetgl.dylib` until Phase 5C stages Mesa Freedreno `FD512` |
| `sweetfb_native=1` | Use the native `1080×2160` panel canvas |
| `sweetfb_noconsole=1` | Stop drawing the kernel console over the GUI |
| `sweetfb_stayon=1` | Do not blank the panel during boot |
| `sweetfb_hz=60` | 60 Hz SDM660 MDP5 hardware double-buffered scanout (Phase 5A verified; `sweetfb_mdp=0` forces software fallback) |
| `sweetouchflip=0` | 1:1 `1080×2160` QUP4 `synaptics_dsx@4b` touch mapping (`sweetouchi2c=0` disables touch; Phase 4 verified) |
| `sweetbattery=1` | Enable battery reporting (enabled by default for `osborn` in `shim/build.sh`; `sweetkeys=0` disables buttons) |
| `sweetlog=0` / `sweetlog=1` | `1` enables the 4 MiB persistent console ring on `system` (`mmcblk0p43`); `0` disables it |
| `sweetusb=N` | `0` off; `1` read-only probe; `2` CDC-NCM gadget + live UDP log; `3` powers USB GDSC/clocks first (verified on `osborn`) |
| `sweetusbhold=1` | Stop in `IOFindBSDRoot` after USB probe (no root mount / no `userdata` writes; used in Phase 2) |
| `sweetusblog=0` | Keep USB gadget, disable UDP 5140 live log |
| `sweetusbfix=N` | DWC3 bring-up bitmask (default `7`) |
| `sweetusbncm=0` | CDC-ECM instead of CDC-NCM (default NCM works with Windows UsbNcm, macOS, Linux) |
| `sweetrtcoff=N` | Seconds added to PM660 `rtc0` raw count; on `osborn`, `rtc0` resets if battery/power is disconnected, so re-measure if needed |
| `cs_enforcement_disable=1` | Do not kill the unsealed root |
| `unentitled_ios_sim_launch=1` | Allow iOS platform binaries to exec |
| `launchd_unsecure_cache=1` | Skip AMFI service lookup in the cache loader |
| `wdt=-1 wdt_test=no_user_checkin` | Keep the bring-up watchdog quiet |
| `serial=1` | Serial console |

## Live log over USB

With `sweetusb=3` (or `2`), `osborn` enumerates as `1209:0001` (`ios-sweet Sweet iOS (USB NCM)`, `ue0` `192.168.7.2/24`) and streams the console over UDP to `192.168.7.1:5140`.

From an elevated Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File tools\usbnet-windows.ps1 -Log live.txt
```

On macOS/Linux:

```bash
sudo ip addr add 192.168.7.1/24 dev <usb-if> && sudo ip link set <usb-if> up
nc -ul 5140
ping 192.168.7.2
```

> **Note:** On a fresh rootfs without `tools/sweet-ssh.py`'s static `configd` `ue0` entry, `configd` can clear/expire `192.168.7.2` ARP shortly after `SpringBoard` finishes booting even while the USB CDC-NCM link stays `Up`.

## What a healthy `osborn` Phase 3 boot looks like

```
SELF=0x80080000 DTB=0x83200000 RAMBASE=0x80000000 RAMSIZE=0x80000000
SWEET CPU: requested=4 selected=4
WHYRED SDHCI: ADMA2 read #40960: ... = 38238 KiB/s
BSD root: emmcroot0
SWEET FB: display on
SWEET FB: swap 10 layer 0 surface 3 1080x2160 fmt 0x42475241 bpr 4352
```

## Log ring (`SANTONILOG1`)

When `sweetlog=1` is enabled, the kernel writes a 4 MiB `SANTONILOG1` circular ring to the first 8193 sectors of `system` (`mmcblk0p43` on `osborn`). Pull it from TWRP:

```bash
adb push tools/pull-sweetlog.sh /tmp/
adb shell sh /tmp/pull-sweetlog.sh
adb pull /tmp/sweetlog.bin sweetlog.bin
python3 tools/sweet-log.py sweetlog.bin boot.txt
```

## Recovery when iOS is stuck

Physical buttons work in iOS with patch `0800` (unless booted with `sweetkeys=0`). If the device is unresponsive:

1. Hold **Power** (or **Power + Volume Up** / **Power + Volume Down**) for 15–30 s for PMIC hardware reset.
2. **Power + Volume Up** enters Fastboot; **Power + Volume Down** enters Recovery.
3. To return to TWRP, flash your backed-up TWRP `recovery.img` from fastboot (`fastboot flash recovery recovery.img`).

## First boot vs later boots

- **First boot on a fresh root image:** `DataMigration` runs (`t~1175s` in Phase 3 on `osborn`). Let it finish without interrupting power.
- **Later boots:** The image carries `/private/var/mobile/Library/Preferences/com.apple.DataMigration.plist` with `LastSystemVersion = 20H392`, so subsequent boots skip `DataMigration`.

## Known non-fatal messages

- `libignition: failed to lookup preboot: 25` — preboot volume is absent; boot continues unsealed.
- `mount: data volume missing, but not required in env: 0` — `/private/var` lives on the root HFSX partition.
- `SWEET AKS: securityd sel 10 … -> 0xe00002c7` — `WrapKey` returns `kIOReturnUnsupported` unless needed.
- `CRASH driverkitd` — known userspace crash; does not stop boot.
- `CODE SIGNING: cs_validate_page … no hash to validate` — expected with an unsealed root.
