# iOS 16 on the Smartisan Nut Pro 2 (`osborn` / 坚果 Pro 2)

A non-commercial research port of **XNU 8796** (Darwin 22 / iOS 16) and the **iPhone X (D22AP) iOS 16.7.16 (`20H392`) userland** to the **Smartisan Nut Pro 2** (`osborn` / `OS105`, Qualcomm SDM660 / Snapdragon 660), built on top of the `lavender-ios16` SDM660 bring-up tree.

> **Status (`osborn` Phase 3 complete):** Boots from an AVB 1.0 self-signed `recovery` shim into XNU 8796 (`[0xB0000000, 0x100000000)` 1.25 GiB contiguous RAM window) and reaches the **`1080×2160` iOS 16.7.16 `SpringBoard` lock screen** with **4× Cortex-A73 Gold CPUs**, **SDCC v5 ADMA2 eMMC** (`~38 MB/s` sustained reads), **USB CDC-NCM networking** (`192.168.7.2`, ping + live UDP 5140 kernel log), and software `AppleCLCD` display composition. **Next:** Phase 4 (QUP4 `synaptics_dsx@4b` touch + remapped physical buttons), Phase 5 (Adreno 512 GPU + MDP5 60 Hz scanout), and Phase 6 (WCN3990 Wi-Fi). This is an active research bring-up, not a daily driver. No Apple binaries are distributed in this repository.

---

## What works on `osborn`

| Area | Status | Notes |
| --- | --- | --- |
| Bare-metal Shim & AVB 1.0 | **Works** | `BOARD=osborn` shim (`resources/osborn_dtb.bin`, `qcom,board-id=<0x1000b 0x0>`) self-signed with `tools/sign_avb1.py` (`BootSignature` DER ASN.1), booted from `recovery` (`Power + Vol Down`) |
| XNU kernel boot | **Works** | `xnu-8796` (`kernel.development.lavender`), Mach-O arm64, `PHYS_BASE=0xB0000000` / `MEM_SIZE=0x50000000` (1.25 GiB contiguous below 4 GiB, avoiding `ramoops_mem@ac000000`) |
| CPU bring-up | **Works** | 4× Cortex-A73 Gold (`0x100..0x103`, 16 KiB pages, `TGran16=1`, `cpus=4`); 4× Cortex-A53 Silver (`0x0..0x3`, `TGran16=0`) parked via PSCI |
| GICv3 / timers | **Works** | GIC `0x17a00000` / `0x17b00000` (`GICD=0x12`, `GICR=0x17B80000`), 19.2 MHz architected timer (`0x17920000`) |
| eMMC (SDCC v5) | **Works** | Samsung `DH6DMB` 64 GB eMMC 5.1 (`0x0c0c4000`, SPI 110); `sweetemmc_mode=2` ADMA2 sustained `38,238 KiB/s` reads, HFSX root on `userdata` (`rd=emmcroot0`, `46.93 GiB` partition) |
| Display (ABL splash / SW) | **Works** | BOE TD4310 `1080×2160` portrait panel, stride `4320`, `a8r8g8b8`, continuous splash at `0x9d400000` (`lavgpu=0 sweetfb_mdp=0` in Phase 3) |
| iOS 16.7.16 UI | **Works** | Completed first-boot `DataMigration` and reached `SpringBoard` `1080×2160` lock screen (`SWEET FB: swap 10..17`) |
| USB networking | **Works** | DWC3 (`0x0a800000`) + QUSB2 PHY (`0x0c012000`), CDC-NCM (`192.168.7.2`, 1–2 ms ping), live UDP 5140 kernel log (`sweetusb=3`, `sweetusbhold=1` verified past 180 s) |
| Code signing bring-up | **Works** | `cs_enforcement_disable=1`, `unentitled_ios_sim_launch=1`, `launchd_unsecure_cache=1`, built-in AMFI/AKS stubs |

---

## What does not work yet (Next Phases)

| Area | Status | Notes |
| --- | --- | --- |
| Touch (Phase 4) | **Pending** | Synaptics DSX (`synaptics,dsx-i2c`) at `0x4b` on BLSP1 **QUP4** (`0x0c178000`, SPI 98), IRQ GPIO 67, reset GPIO 66 (panel incell reset GPIO 53), `1080×2160` (`x-flip`/`y-flip`). Currently booted with `sweetouchi2c=0` |
| Physical buttons (Phase 4) | **Pending** | `osborn` differs from `lavender`: Power = PM660 PON `kpdpwr`, **Vol+ = PM660 PON `resin`**, **Vol- = TLMM GPIO 42** (active-low), Smart Key = TLMM GPIO 44. Currently booted with `sweetkeys=0` |
| Adreno 512 GPU & MDP5 60 Hz (Phase 5) | **Pending** | `a512_zap.{b00,b01,b02,elf,mdt}` and `a530_{pfp,pm4}.fw` captured locally; `LavenderGPU` + MDP5 `CTL0` double-buffered 60 Hz scanout not yet enabled on `osborn` |
| Wi-Fi (WCN3990, Phase 6) | **Pending** | `wlanmdsp.mbn`, `bdwlan.*`, and `Data.msc` captured locally from `modem`; WCN3990 + SDM660 MSS PIL bring-up pending after Phases 4–5 |
| Audio | **Missing** | Uses `max98927@3a` on QUP2 (`0x0c176000`, reset GPIO 43) + PM660L analog codec (`0xf000`) |
| Bluetooth / Camera | **Missing** | WCN3990 BT UART and camera stack not brought up |
| RTC / `configd` `ue0` persistence | **Partial** | `rtc0` resets if power is disconnected (`sweetrtcoff=` needs re-measuring if battery disconnected); `sweet-ssh.py` static `ue0` config not yet applied to keep `192.168.7.2` ARP alive after `SpringBoard` |

---

## `osborn` Bring-up Milestones

- **Phase 3 — eMMC ADMA2 + HFSX Root & `SpringBoard` Lock Screen.** Flashed `22208 MiB` iOS 16.7.16 (`20H392`) HFSX rootfs (CI Run `49598437042`) to `userdata` (`mmcblk0p49`) and booted `osborn-phase3-sw-mode2-signed.img` (`sweetemmc_mode=2`, `lavgpu=0`, `sweetfb_mdp=0`). Completed `DataMigration`, sustained `38,238 KiB/s` ADMA2 reads, and rendered the `1080×2160` `SpringBoard` lock screen (`SWEET FB: swap 10..17` at `t=1175..1200s`).
- **Phase 2 — XNU 8796 + USB CDC-NCM.** Booted `osborn-phase2-xnu-signed.img` read-only (`sweetusbhold=1 sweetusb=3 cpus=4`) with the `[0xB0000000, 0x100000000)` (`1.25 GiB`) physical memory window. Enumerated USB CDC-NCM (`192.168.7.2`, 1–2 ms ping), captured UDP 5140 live logs, and held stable past 180 s (`rx 484 tx 54`).
- **Phase 1 — Bare-metal Shim & Display.** Added `BOARD_OSBORN` (`1080×2160`, `[0x80000000, ...)` guard, `resources/osborn_dtb.bin`, `tools/sign_avb1.py`). Booted from `recovery`, woke Gold core `0x100` (`TGran16=1`) from Silver `0x51AF8014`, initialized GICv3 (`0x17B80000`), and displayed the centered Apple logo at `0x9d400000`.
- **Phase 0 — Hardware Capture & Baseline CI.** Captured live `/sys/firmware/fdt`, GPT, `dmesg`, firmware blobs (`a512_zap.*`, `wlanmdsp.mbn`, `bdwlan.*`), and partition backups (`boot`, `recovery`, `abl`, `modemst1/2`, `fsg`, `persist`, `vbmeta`) in `local-dump/`. Documented in [`docs/HARDWARE-OSBORN.md`](docs/HARDWARE-OSBORN.md).

---

## Hardware (`osborn` vs `lavender` Baseline)

| | Smartisan Nut Pro 2 (`osborn` / `OS105`) | Redmi Note 7 (`lavender` baseline) |
| --- | --- | --- |
| SoC & IDs | Qualcomm SDM660 QRD (`msm-id=0x13d`, `board-id=0x1000b`) | SDM660 MTP (`msm-id=0x13d`, `board-id=0x20008`) |
| CPU | 4× Cortex-A73 Gold (`TGran16=1`, active) + 4× A53 Silver (parked) | Same |
| RAM & XNU Map | 4 GB starting at **`0x80000000`**; XNU uses **`[0xB0000000, 0x100000000)`** (1.25 GiB, above `ramoops_mem@ac000000`) | Base `0x40000000` |
| Flash | 64 GB Samsung `DH6DMB` eMMC 5.1 (`0x0c0c4000`, SPI 110); `userdata` `46.93 GiB` | 32/64 GB eMMC 5.1 |
| Display | BOE TD4310 **1080×2160**, stride `4320`, `0x9d400000`, MDP5 `0x0c901000` | 1080×2340, stride `4320` |
| Touch | **Synaptics DSX** (`synaptics,dsx-i2c`) at **`0x4b`** on **QUP4** (`0x0c178000`, SPI 98), GPIO 67/66 | Novatek NT36672A at `0x62` on QUP1 |
| Physical Buttons | Power (`kpdpwr`), **Vol+ (`resin`)**, **Vol- (TLMM GPIO 42)**, Smart Key (GPIO 44) | Power (`kpdpwr`), Vol- (`resin`), Vol+ (PM660L GPIO 7) |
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
  -> 1080x2160 iOS 16.7.16 lock screen
```

Phase 3 verified boot arguments on `osborn`:

```
rd=emmcroot0 emmcrw=1 rootrw=1
cs_enforcement_disable=1 unentitled_ios_sim_launch=1 launchd_unsecure_cache=1
wdt=-1 wdt_test=no_user_checkin cpus=4
sweetemmc_mode=2 lavgpu=0 sweetfb_mdp=0 sweetfb_hz=30 sweetfb_stayon=1 sweetfb_noconsole=1
sweetouchi2c=0 sweetkeys=0 sweetlog=0 sweetusb=3
```

See [`docs/BOOT.md`](docs/BOOT.md) for key combos, AVB 1.0 signing, and USB / `SANTONILOG1` log capture.

---

## Build & Sign

This repository tracks the `osborn` shim/ADT/DTB/AVB1 additions on top of the `lavender` XNU patch series (`0001`–`0760`). Apple's XNU source is fetched from Apple's open-source release at build time; Apple binaries (IPSW, product ADT, root filesystem) are never included.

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
  WHAT-WORKS.md             osborn Phase 0-3 status + upstream lavender reference
  BUILD.md, BOOT.md, ...    build, AVB 1.0 signing, boot/log capture, restore runbook
xnu/patches/                full XNU 8796 patch series (0001-0760)
  support/                  native IOKit drivers staged post-patch
shim/                       boot shim (BOARD_OSBORN 1080x2160 + [0x80000000, ...] guard)
resources/
  osborn_dtb.bin            Smartisan Nut Pro 2 DTB (msm-id 0x13d, board-id 0x1000b)
  lavender_dtb.bin          upstream Redmi Note 7 DTB
drivers/                    synced source mirrors of XNU drivers
tools/
  sign_avb1.py              AVB 1.0 BootSignature signer/verifier for osborn ABL
  mkadt.py, check_payload.py, ...
tests/                      patch validation and host tests
.github/workflows/xnu.yml   kernel, rootfs, and payload CI
```

---

## Legal

This is a non-commercial research project. XNU is open source under the Apple Public Source License; the iOS userland, IPSW, device trees, and other Apple binaries are **not** distributed in this repository. Do not use this project with personal data or an Apple ID. See [`docs/LEGAL.md`](docs/LEGAL.md).

---

## Contributing / Next Targets

- **Phase 4:** Implement `osborn` physical button mapping (PM660 PON `resin` for Vol+, TLMM GPIO 42 for Vol-) and QUP4 `synaptics_dsx@4b` touch (`1080×2160`).
- **Phase 5:** Enable Adreno 512 GPU (`LavenderGPU` + `sweetgl.dylib`) and MDP5 60 Hz double-buffered scanout on the BOE TD4310 `1080×2160` panel.
- **Phase 6:** Bring up WCN3990 Wi-Fi (`wlanmdsp.mbn` + `bdwlan.*`) and `sweet-ssh.py` static `ue0` persistence for SSH over USB.
