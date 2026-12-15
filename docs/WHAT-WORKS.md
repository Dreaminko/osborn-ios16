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
| Phase 4: Touch (`synaptics_dsx@4b` QUP4) & Buttons | Pending | Vol+ = PON `resin`, Vol- = TLMM GPIO 42; touch on BLSP1 QUP4 (`0x0c178000`, `0x4b`, GPIO 67/66, `1080×2160`) |
| Phase 5: Adreno 512 GPU & MDP5 60 Hz | Pending | Local `a512_zap.*` and `a530_{pfp,pm4}.fw` extracted |
| Phase 6: WCN3990 Wi-Fi | Pending | Local `wlanmdsp.mbn`, `bdwlan.*`, and `Data.msc` extracted |

### `osborn` Subsystem Breakdown

| Subsystem | Status | Evidence / Notes |
| --- | --- | --- |
| XNU kernel | **Works** | `xnu-8796`, `kernel.development.lavender`, Mach-O arm64, `PHYS_BASE=0xB0000000`, `MEM_SIZE=0x50000000` (1.25 GiB contiguous above `ramoops_mem@ac000000`) |
| CPU | **Works** | 4× Cortex-A73 Gold (`0x100..0x103`, 16 KiB pages, `TGran16=1`, `cpus=4`); 4× Cortex-A53 Silver parked via PSCI |
| GICv3 & timers | **Works** | `0x17a00000` / `0x17b00000` (`GICD=0x12`, `GICR=0x17B80000`), 19.2 MHz timer (`0x17920000`) |
| eMMC (SDCC v5) | **Works** | Samsung `DH6DMB` 64 GB (`0x0c0c4000`, SPI 110); `sweetemmc_mode=2` ADMA2 sustained `38,238 KiB/s` read |
| HFSX root | **Works** | `22208 MiB` iOS 16.7.16 (`20H392`) rootfs on `userdata` (`mmcblk0p49`, `46.93 GiB`), `rd=emmcroot0` |
| Display / `SpringBoard` | **Works (SW)** | BOE TD4310 `1080×2160` portrait, stride `4320`, `0x9d400000`; `lavgpu=0 sweetfb_mdp=0`, reached lock screen (`SWEET FB: swap 10..17`) |
| USB network (CDC-NCM) | **Works** | `192.168.7.2`, 1–2 ms ping, UDP 5140 live console (`phase2-usb.log` / `phase3-usb.log`); `sweet-ssh.py` static `ue0` persistence not yet applied |
| Touch (`synaptics_dsx@4b`) | **Pending** | Booted with `sweetouchi2c=0` in Phase 3; Phase 4 adapts QUP4 (`0x0c178000`, `0x4b`, `1080×2160`) |
| Physical buttons | **Pending** | Booted with `sweetkeys=0` in Phase 3; Phase 4 maps PON `resin` -> Vol+ and TLMM GPIO 42 -> Vol- |
| Adreno 512 / MDP5 60 Hz | **Pending** | Phase 5 target (`a512_zap.*` extracted locally) |
| WCN3990 Wi-Fi | **Pending** | Phase 6 target (`wlanmdsp.mbn` & `bdwlan.*` extracted locally) |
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
