# iOS 16 on the Smartisan Nut Pro 2 (`osborn` / 坚果 Pro 2)

A non-commercial research port of **XNU 8796** (Darwin 22 / iOS 16) and the **iPhone X (D22AP) iOS 16.7.16 (`20H392`) userland** to the **Smartisan Nut Pro 2** (`osborn` / `OS105`, Qualcomm SDM660 / Snapdragon 660), built on top of the `lavender-ios16` SDM660 bring-up tree.

> **Status (`osborn` Phase 5B complete; Phase 5C in progress):** Boots from an AVB 1.0 self-signed `recovery` shim into XNU 8796 (`[0xB0000000, 0x100000000)` 1.25 GiB contiguous RAM window) and reaches the **`1080×2160` iOS 16.7.16 `SpringBoard` lock screen, home screen, Control Center, and Settings** with **4× Cortex-A73 Gold CPUs**, **SDM660 MDP5 60 Hz hardware double-buffered scanout**, **Adreno 512 GPU hardware & `LavenderGPU` IOKit service** (using native Smartisan-signed `a512_zap` firmware), **QUP4 `synaptics_dsx@4b` touch**, **remapped physical buttons**, **SDCC v5 ADMA2 eMMC** (`~38 MB/s`), and **USB CDC-NCM networking** (`192.168.7.2`). Mesa Freedreno `FD512` `sweetgl.dylib` ([`tools/sweetgl/`](tools/sweetgl/), [`.github/workflows/sweetgl.yml`](.github/workflows/sweetgl.yml)) is now in-tree and built by CI (Run `49717406022`) for Phase 5C `backboardd` GLES bring-up; Phase 6 (WCN3990 Wi-Fi) follows. This is an active research bring-up, not a daily driver. No Apple binaries are distributed in this repository.

---

## What works on `osborn`

| Area | Status | Notes |
| --- | --- | --- |
| Bare-metal Shim & AVB 1.0 | **Works** | `BOARD=osborn` shim (`resources/osborn_dtb.bin`, `qcom,board-id=<0x1000b 0x0>`) self-signed with `tools/sign_avb1.py` (`BootSignature` DER ASN.1), booted from `recovery` (`Power + Vol Down`) |
| XNU kernel boot | **Works** | `xnu-8796` (`kernel.development.lavender`), Mach-O arm64, `PHYS_BASE=0xB0000000` / `MEM_SIZE=0x50000000` (1.25 GiB contiguous below 4 GiB, avoiding `ramoops_mem@ac000000`) |
| CPU bring-up | **Works** | 4× Cortex-A73 Gold (`0x100..0x103`, 16 KiB pages, `TGran16=1`, `cpus=4`); 4× Cortex-A53 Silver (`0x0..0x3`, `TGran16=0`) parked via PSCI |
| GICv3 / timers | **Works** | GIC `0x17a00000` / `0x17b00000` (`GICD=0x12`, `GICR=0x17B80000`), 19.2 MHz architected timer (`0x17920000`) |
| eMMC (SDCC v5) | **Works** | Samsung `DH6DMB` 64 GB eMMC 5.1 (`0x0c0c4000`, SPI 110); `sweetemmc_mode=2` ADMA2 sustained `38,238 KiB/s` reads, HFSX root on `userdata` (`rd=emmcroot0`, `46.93 GiB` partition) |
| Display / MDP5 60 Hz | **Works** | BOE TD4310 `1080×2160` portrait panel, stride `4320`, `0x9d400000`; smooth SDM660 MDP5 60 Hz hardware double-buffered scanout verified in Phase 5A (`sweetfb_hz=60`) |
| Adreno 512 GPU (`LavenderGPU`) | **Hardware & Service Work (`sweetgl` built)** | Phase 5B: native Smartisan-signed `a512_zap.{mdt,b02}` TZ auth (`ret 0 res 0`), GX GDSC ON, 160 MHz PLL, SMMU CB4 `64-bit+UCHE ready`, `TRUST 00000000`, `LavenderGPU` IOKit service active (`lavgpu=30`); Mesa Freedreno `FD512` `sweetgl.dylib` ([`tools/sweetgl/`](tools/sweetgl/), CI Run `49717406022`) built & staged for Phase 5C on-device testing |
| iOS 16.7.16 UI | **Works** | Completed `DataMigration` and renders `1080×2160` Lock Screen, Home Screen, Control Center, and Settings smoothly |
| Touch (`synaptics_dsx@4b`) | **Works** | Patch `0800`: QUP4 bit-bang I2C (TLMM NORTH GPIO 14/15, `0x4b`, `err=0`), `1080×2160` 1:1 multi-touch under `sweetouchflip=0` (126–320 ms frame latency queued for speedup if needed) |
| Physical buttons | **Works** | Patch `0800`: Power (`KPDPWR`), Vol+ (PM660 PON `RESIN`), Vol- (TLMM SOUTH GPIO 42), Smart Key/Home (TLMM SOUTH GPIO 44) verified on-device |
| USB networking | **Works** | DWC3 (`0x0a800000`) + QUSB2 PHY (`0x0c012000`), CDC-NCM (`192.168.7.2`, 1–2 ms ping), live UDP 5140 kernel log (`sweetusb=3`) |
| Code signing bring-up | **Works** | `cs_enforcement_disable=1`, `unentitled_ios_sim_launch=1`, `launchd_unsecure_cache=1`, built-in AMFI/AKS stubs |

---

## What does not work yet (Next Phases)

| Area | Status | Notes |
| --- | --- | --- |
| Userland GLES (`sweetgl.dylib`, Phase 5C) | **In progress** | [`tools/sweetgl/`](tools/sweetgl/) + [`.github/workflows/sweetgl.yml`](.github/workflows/sweetgl.yml) added (`e06d4c9`–`5b02b13`); Mesa `26.3.0-rc2` Freedreno `FD512` `sweetgl.dylib` built by CI Run `49717406022` and staged (`osborn-sweetgl-stage-v3.bin`), on-device `backboardd` GLES verification in progress |
| Wi-Fi (WCN3990, Phase 6) | **Pending** | `wlanmdsp.mbn`, `bdwlan.*`, and `Data.msc` captured locally from `modem`; WCN3990 + SDM660 MSS PIL bring-up pending after Phase 5 |
| Audio | **Missing** | Uses `max98927@3a` on QUP2 (`0x0c176000`, reset GPIO 43) + PM660L analog codec (`0xf000`) |
| Bluetooth / Camera | **Missing** | WCN3990 BT UART and camera stack not brought up |
| RTC / `configd` `ue0` persistence | **Partial** | `rtc0` resets if power is disconnected (`sweetrtcoff=` needs re-measuring if battery disconnected); `sweet-ssh.py` static `ue0` config not yet applied to keep `192.168.7.2` ARP alive after `SpringBoard` |

---

## `osborn` Bring-up Milestones

- **Phase 5C (In progress) — Mesa Freedreno `FD512` `sweetgl.dylib`.** Added [`tools/sweetgl/`](tools/sweetgl/) and [`.github/workflows/sweetgl.yml`](.github/workflows/sweetgl.yml) (`e06d4c9`–`5b02b13`: Mesa `26.3.0-rc2` + `sweet_drm` + EAGL shim with `copy_surface` / CPU-backed `fmt=0` `attachImage` bitmap fallbacks). CI Run `49717406022` built `sweetgl.dylib` (`19.2 MiB`), staged locally for on-device GLES testing.
- **Phase 5B — Adreno 512 Hardware & `LavenderGPU` Service.** Replaced Xiaomi-signed `a512_zap` with `osborn`'s native Smartisan-signed `a512_zap.{mdt,b02}` via reversible `LAVUPD01` (`osborn-gpu-zap.upd`). Passed all GPU hardware gates (`init_image/mem_setup/auth_and_reset: ret 0 res 0`, `TRUST 00000000`, `64-bit+UCHE ready`, `LavenderGPU: service started`).
- **Phase 5A — MDP5 60 Hz Double-Buffered Scanout.** Verified smooth 60 Hz hardware double-buffered scanout (`sweetfb_hz=60`, `lavgpu=0`) across Lock Screen, Home Screen, Control Center, and Settings with no tearing or ghosting.
- **Phase 4 — Physical Buttons & QUP4 `synaptics_dsx@4b` Touch.** Added `xnu/patches/0800-osborn-keys-and-synaptics-touch.patch` (CI Run `49617287782`) and enabled `sweetbattery=1` for `osborn` in `shim/build.sh`. Verified Power (`KPDPWR`), Vol+ (`RESIN`), Vol- (TLMM GPIO 42), Smart Key/Home (TLMM GPIO 44), and `1080×2160` 1:1 multi-touch (`err=0`, `sweetouchflip=0`).
- **Phase 3 — eMMC ADMA2 + HFSX Root & `SpringBoard` Lock Screen.** Flashed `22208 MiB` iOS 16.7.16 (`20H392`) HFSX rootfs (CI Run `49598437042`) to `userdata` (`mmcblk0p49`), sustained `38,238 KiB/s` ADMA2 reads, completed `DataMigration`, and reached the `1080×2160` `SpringBoard` lock screen (`SWEET FB: swap 10..17`).
- **Phase 2 — XNU 8796 + USB CDC-NCM.** Booted `osborn-phase2-xnu-signed.img` read-only (`sweetusbhold=1 sweetusb=3 cpus=4`) with `[0xB0000000, 0x100000000)` (`1.25 GiB`), CDC-NCM (`192.168.7.2`, 1–2 ms ping), and UDP 5140 live logs past 180 s.
- **Phase 1 — Bare-metal Shim & Display.** Added `BOARD_OSBORN` (`1080×2160`, `[0x80000000, ...)` guard, `resources/osborn_dtb.bin`, `tools/sign_avb1.py`). Booted from `recovery`, woke Gold `0x100` (`TGran16=1`), and displayed the centered Apple logo at `0x9d400000`.
- **Phase 0 — Hardware Capture & Baseline CI.** Captured live `/sys/firmware/fdt`, GPT, `dmesg`, firmware blobs (`a512_zap.*`, `wlanmdsp.mbn`, `bdwlan.*`), and partition backups in `local-dump/`. Documented in [`docs/HARDWARE-OSBORN.md`](docs/HARDWARE-OSBORN.md).

---

## Hardware (`osborn` vs `lavender` Baseline)

| | Smartisan Nut Pro 2 (`osborn` / `OS105`) | Redmi Note 7 (`lavender` baseline) |
| --- | --- | --- |
| SoC & IDs | Qualcomm SDM660 QRD (`msm-id=0x13d`, `board-id=0x1000b`) | SDM660 MTP (`msm-id=0x13d`, `board-id=0x20008`) |
| CPU | 4× Cortex-A73 Gold (`TGran16=1`, active) + 4× A53 Silver (parked) | Same |
| RAM & XNU Map | 4 GB starting at **`0x80000000`**; XNU uses **`[0xB0000000, 0x100000000)`** (1.25 GiB, above `ramoops_mem@ac000000`) | Base `0x40000000` |
| Flash | 64 GB Samsung `DH6DMB` eMMC 5.1 (`0x0c0c4000`, SPI 110); `userdata` `46.93 GiB` | 32/64 GB eMMC 5.1 |
| Display | BOE TD4310 **1080×2160**, stride `4320`, `0x9d400000`, MDP5 `0x0c901000` | 1080×2340, stride `4320` |
| Touch | **Synaptics DSX** (`synaptics,dsx-i2c`) at **`0x4b`** on **QUP4** (`0x0c178000`, TLMM GPIO 14/15), GPIO 67/66 | Novatek NT36672A at `0x62` on QUP1 |
| Physical Buttons | Power (`kpdpwr`), **Vol+ (`resin`)**, **Vol- (TLMM GPIO 42)**, Smart Key/Home (TLMM GPIO 44) | Power (`kpdpwr`), Vol- (`resin`), Vol+ (PM660L GPIO 7) |
| Bootloader | Qualcomm UEFI ABL requiring **AVB 1.0 `BootSignature`**; **Power+Vol Up = Fastboot**, **Power+Vol Down = Recovery** | Unlocked Xiaomi ABL; Power+Vol Up = Recovery |

See [`docs/HARDWARE-OSBORN.md`](docs/HARDWARE-OSBORN.md) for the complete `osborn` FDT, memory-map, GPIO, and GPT reference.

---

## How it boots

```
Smartisan UEFI ABL (AVB 1.0 BootSignature verified)
  -> recovery partition: AVB 1.0 signed osborn shim (Power + Volume Down)
  -> XNU 8796 kernel + osborn ADT (PHYS_BASE=0xB0000000, 1.25 GiB) + boot args
  -> HFSX root from userdata (mmcblk0p49, rd=emmcroot0)
  -> launchd -> DataMigration -> backboardd -> SpringBoard
  -> 1080x2160 iOS 16.7.16 lock screen & home screen (MDP5 60 Hz + touch + buttons)
```

Phase 5B verified boot arguments on `osborn`:

```
rd=emmcroot0 emmcrw=1 rootrw=1
cs_enforcement_disable=1 unentitled_ios_sim_launch=1 launchd_unsecure_cache=1
wdt=-1 wdt_test=no_user_checkin cpus=4
sweetemmc_mode=2 lavgpu=30 lavgpudelay=3 lavgpuclk=160 lavinject=-
sweetfb_hz=60 sweetfb_stayon=1 sweetfb_noconsole=1
sweetouchflip=0 sweetbattery=1 sweetusb=3
```

See [`docs/BOOT.md`](docs/BOOT.md) for key combos, AVB 1.0 signing, and USB / `SANTONILOG1` log capture.

---

## Build & Sign

This repository tracks the `osborn` XNU patch (`0800`), shim/ADT/DTB/AVB1 additions on top of the `lavender` XNU patch series (`0001`–`0760`). Apple's XNU source is fetched from Apple's open-source release at build time; Apple binaries (IPSW, product ADT, root filesystem) are never included.

1. **Kernel (`kernel.development.lavender`)**: Built by [`.github/workflows/xnu.yml`](.github/workflows/xnu.yml) on `macos-15-intel` (or reused via `kernel_source_run_id`).
2. **Shim (`osborn`)**: Build with `BOARD=osborn`, `resources/osborn_dtb.bin`, and `tools/mkadt.py --board osborn`:
   ```bash
   BOARD=osborn ROOTDEV=emmcroot0 NO_DUMMY_RAMDISK=1 \
     EXTRA_CMDLINE="..." shim/build.sh /path/to/kernel.development.lavender
   ```
3. **AVB 1.0 Sign**: Smartisan ABL requires a valid AVB 1.0 `BootSignature` on `recovery`:
   ```bash
   python3 tools/sign_avb1.py -i shim/out/shim-boot.img -o osborn-signed.img --target /recovery
   ```
4. **Root filesystem & Flash**: Build the `22208 MiB` HFSX image from the iPhone X (`D22AP`) iOS 16.7.16 IPSW, flash to `userdata` (`46.93 GiB` on `osborn`), flash `osborn-signed.img` to `recovery`, and boot with **Power + Volume Down**.

See [`docs/BUILD.md`](docs/BUILD.md) for full instructions and verification commands.

---

## Repository layout

```
README.md                   this file (Smartisan Nut Pro 2 / osborn)
README.es.md                Spanish summary (osborn)
docs/
  HARDWARE-OSBORN.md        full osborn FDT, RAM, MDP5, GPT, GPIO, and bring-up report
  WHAT-WORKS.md             osborn Phase 0-5B status + upstream lavender reference
  BUILD.md, BOOT.md, ...    build, AVB 1.0 signing, boot/log capture, restore runbook
xnu/patches/                full XNU 8796 patch series (0001-0760 + 0800 osborn keys/touch)
  support/                  native IOKit drivers staged post-patch
shim/                       boot shim (BOARD_OSBORN 1080x2160 + [0x80000000, ...] guard)
resources/
  osborn_dtb.bin            Smartisan Nut Pro 2 DTB (msm-id 0x13d, board-id 0x1000b)
  lavender_dtb.bin          upstream Redmi Note 7 DTB
drivers/                    synced source mirrors of XNU drivers
tools/
  sign_avb1.py              AVB 1.0 BootSignature signer/verifier for osborn ABL
  sweetgl/                  Mesa Freedreno FD512 + EAGL/libdrm shim -> sweetgl.dylib
  mkadt.py, check_payload.py, ...
tests/                      patch validation and host tests
.github/workflows/
  xnu.yml                   kernel, rootfs, and payload CI
  sweetgl.yml               Mesa Freedreno FD512 sweetgl.dylib CI
```

---

## Legal

This is a non-commercial research project. XNU is open source under the Apple Public Source License; the iOS userland, IPSW, device trees, and other Apple binaries are **not** distributed in this repository. Do not use this project with personal data or an Apple ID. See [`docs/LEGAL.md`](docs/LEGAL.md).

---

## Contributing / Next Targets

- **Phase 5C:** Complete on-device verification of Mesa Freedreno `FD512` `/usr/lib/sweetgl.dylib` (CI Run `49717406022`) on `osborn` without `lavinject=-` for full `backboardd` GLES hardware rendering.
- **Phase 6:** Bring up WCN3990 Wi-Fi (`wlanmdsp.mbn` + `bdwlan.*`) and `sweet-ssh.py` static `ue0` persistence for SSH over USB.
- **Touch speedup (optional):** Reduce QUP4 bit-bang I2C `sda_release` timeout latency (`126–320 ms` frame time) or transition to hardware QUP4 I2C.
