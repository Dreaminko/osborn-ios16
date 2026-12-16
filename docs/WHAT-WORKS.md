# What works / what does not

This repository targets the **Smartisan Nut Pro 2 (`osborn` / `OS105`)** bring-up on top of the `lavender-ios16` (`lavender`) SDM660 XNU 8796 + iOS 16.7.16 (`20H392`) codebase. It is an active research bring-up, not a daily driver.

---

## Smartisan Nut Pro 2 (`osborn`) Bring-up Status

| Phase / Subsystem | Status | Notes & Evidence |
| --- | --- | --- |
| Phase 0: Hardware capture & baseline CI | **Done** | Captured live FDT/GPT/firmware/backups in `local-dump/`; documented in [`docs/HARDWARE-OSBORN.md`](HARDWARE-OSBORN.md); baseline CI Run `49585604955` green |
| Phase 1: Bare-metal Shim & Display | **Done** | AVB 1.0 self-signed shim (`tools/sign_avb1.py`) booted from `recovery` on `osborn` (`0x9d400000`, 1080×2160); Silver `0x51AF8014` woke Gold `0x100` (`0x51AF8002`, `TGran16=1`), `SELF=0x80080000`, `DTB=0x83200000`, `RAMBASE=0x80000000`, `GICD=0x12`, `GICR=0x17B80000`, centered Apple logo |
| Phase 2: XNU 8796 + USB CDC-NCM | **Done** | Booted XNU 8796 (`osborn-phase2-xnu-signed.img`) read-only with `[0xB0000000, 0x100000000)` (1.25 GiB), `sweetusbhold=1 sweetusb=3 cpus=4`; USB CDC-NCM (`192.168.7.2`, 1–2 ms ping) delivered UDP 5140 live logs (`phase2-usb.log`: `hold 20s .. rx 250 tx 39`) and stayed stable past `hold 180s` (`rx 484 tx 54`) |
| Phase 3: eMMC ADMA2 + HFSX Root / SpringBoard | **Done** | Booted `osborn-phase3-sw-mode2-signed.img` (`sweetemmc_mode=2`, `lavgpu=0 sweetfb_mdp=0`) on `22208 MiB` HFSX `userdata` (CI Run `49598437042`); completed `DataMigration`, reached `1080×2160` `SpringBoard` lock screen (`t=1175..1200s`, `swap 10..17`), ADMA2 read `38238 KiB/s` |
| Phase 4: Touch (`synaptics_dsx@4b` QUP4) & Buttons | **Done** | Patch `0800` (CI Run `49617287782`): Power (`KPDPWR`), Vol+ (`RESIN`), Vol- (TLMM GPIO 42), Smart Key/Home (TLMM GPIO 44) working; `synaptics_dsx@4b` on QUP4 (TLMM GPIO 14/15) `err=0` with 1:1 `1080×2160` coordinates (`sweetouchflip=0`, `osborn-phase4-touch-keys-signed.img`) |
| Phase 5: Adreno 512 GPU & MDP5 60 Hz | **Done** | Phase 5A (MDP5 60 Hz double-buffered scanout, `osborn-phase5-mdp60-signed.img`), Phase 5B (Adreno 512 HW + `osborn` `a512_zap` TZ auth `ret 0` + `TRUST 00000000` + `LavenderGPU`, `osborn-phase5-gpu-mdp60-signed.img`), and Phase 5C (Mesa `26.3.0-rc2` Freedreno `FD512` `sweetgl.dylib` v3, CI Run `49717406022`, `15.3 flushes/s`, `finish avg 2.8–3.8 ms`, `1768` streams, clean Lock Screen/Home/Settings/CC) verified on-device |
| Phase 6: WCN3990 Wi-Fi | **In progress (`0802` added)** | Added [`xnu/patches/0802-osborn-modem-gpt-and-fat16.patch`](../xnu/patches/0802-osborn-modem-gpt-and-fat16.patch) to resolve `osborn`'s `modem` GPT LBA (`735232`, `110 MiB`) + generic FAT16 BPB (pending XNU rebuild and `sweetmodem=3 sweetwlan=4` test) |

### `osborn` Subsystem Breakdown

| Subsystem | Status | Evidence / Notes |
| --- | --- | --- |
| XNU kernel | **Works** | `xnu-8796`, `kernel.development.lavender`, Mach-O arm64, `PHYS_BASE=0xB0000000`, `MEM_SIZE=0x50000000` (1.25 GiB contiguous above `ramoops_mem@ac000000`) |
| CPU | **Works** | 4× Cortex-A73 Gold (`0x100..0x103`, 16 KiB pages, `TGran16=1`, `cpus=4`); 4× Cortex-A53 Silver parked via PSCI |
| GICv3 & timers | **Works** | `0x17a00000` / `0x17b00000` (`GICD=0x12`, `GICR=0x17B80000`), 19.2 MHz timer (`0x17920000`) |
| eMMC (SDCC v5) | **Works** | Samsung `DH6DMB` 64 GB (`0x0c0c4000`, SPI 110); `sweetemmc_mode=2` ADMA2 sustained `38,238 KiB/s` read |
| HFSX root | **Works** | `22208 MiB` iOS 16.7.16 (`20H392`) rootfs on `userdata` (`mmcblk0p49`, `46.93 GiB`), `rd=emmcroot0` |
| Display / `SpringBoard` | **Works (MDP5 60 Hz)** | BOE TD4310 `1080×2160` portrait, stride `4320`, `0x9d400000`; smooth 60 Hz hardware double-buffered scanout verified in Phase 5A (`osborn-phase5-mdp60-signed.img`) |
| USB network (CDC-NCM) | **Works** | `192.168.7.2`, 1–2 ms ping, UDP 5140 live console (`phase2-usb.log` / `phase3-usb.log`); `sweet-ssh.py` static `ue0` persistence not yet applied |
| Touch (`synaptics_dsx@4b`) | **Works** | Patches `0800` + `0801` on QUP4 bit-bang (TLMM NORTH GPIO 14/15, `0x4b`, GPIO 67 IRQ): `1080×2160` 1:1 (`sweetouchflip=0`), `err=0`, `2.61 ms` avg / `2.96 ms` max (`672` frames / 10 s, `rise 0 us`, `osborn-phase5-fasttouch-signed.img`) |
| Physical buttons | **Works** | Patch `0800`: Power (`KPDPWR`), Vol+ (`RESIN`), Vol- (TLMM SOUTH GPIO 42), Smart Key/Home (TLMM SOUTH GPIO 44) verified |
| Adreno 512 / MDP5 60 Hz | **Works** | MDP5 60 Hz double-buffering (Phase 5A), Adreno 512 HW (`osborn` `a512_zap` `ret 0`, `TRUST 00000000`, `LavenderGPU`; Phase 5B), and Mesa `FD512` `sweetgl.dylib` v3 (`5b02b13`, CI Run `49717406022`: `15.3 flushes/s`, `finish avg 2.8–3.8 ms`, `1768` streams, full UI rendering clean; Phase 5C) verified on-device |
| WCN3990 Wi-Fi | **In progress** | Phase 6 target (`0802` resolves `modem` GPT LBA `735232` & FAT16 BPB for native `mba.mbn`/`modem.mdt`/`wlanmdsp.mbn`/`bdwlan.*`; pending XNU rebuild) |
| Audio / BT / Camera | **Missing** | MAX98927L (`0x0c176000` `@3a`) + PM660L analog codec, WCN3990 BT, and camera not implemented |

---

## Upstream Baseline: Redmi Note 7 (`lavender`)

The `osborn` port builds on the upstream `lavender` SDM660 tree (through patch `0729` / `0760`), where the shared SDM660 kernel drivers were originally brought up:

| Subsystem | Upstream `lavender` Status | Notes |
| --- | --- | --- |
| XNU kernel / CPU / GICv3 / SDCC v5 ADMA2 | Works | Shared SDM660 base (`cpus=4`, `sweetemmc_mode=2`, `rd=emmcroot0`) |
| Adreno 512 GPU (`LavenderGPU` + `sweetgl.dylib`) | Works (active bring-up) | Patches `0720`–`0728`: async GPU ring, 192 MiB early contiguous pool, Mesa Freedreno `FD512` (pending Phase 5 verification on `osborn`) |
| SDM660 MDP5 hardware double-buffered scanout | Works | `CTL0` + `CTL_FLUSH` vsync sync (`0727`–`0729`), `sweetfb_hz=60` (pending Phase 5 verification on `osborn`) |
| WCN3990 Wi-Fi (`en0` / `Apple80211`) | In progress (`en0` attached) | Patches `0722`–`0729`: MSS/MODEM PIL (`sweetmodem=3`), RPM-SMD/GLINK/QRTR, RAM-cached TFTP (pending Phase 6 on `osborn`) |
| USB CDC-NCM & SSH | Works | DWC3 + QUSB2 PHY (`0200`, `0210`–`0213`), verified on `osborn` in Phase 2/3 |
| Touch / Buttons | Board-specific | `lavender` uses NT36672A on QUP1 and PM660L GPIO 7; `osborn` uses Synaptics DSX on QUP4 (`0x4b`) and TLMM GPIO 42 (Phase 4) |
| Audio / Bluetooth / Camera | Missing / WIP | `lavaud` platform work in `0500`+ (`lavender` uses PM660L + LPASS; `osborn` also has `max98927@3a` on QUP2) |
