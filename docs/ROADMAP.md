# Roadmap (`osborn` / Smartisan Nut Pro 2)

Phases 0–5B on `osborn` are complete: the device boots an AVB 1.0 self-signed `recovery` shim into XNU 8796 (`[0xB0000000, 0x100000000)` 1.25 GiB), mounts the `22208 MiB` HFSX root from `userdata` via ADMA2 (`~38 MiB/s`), runs USB CDC-NCM networking, drives physical buttons and QUP4 `synaptics_dsx@4b` touch (`1080×2160`), scans out via SDM660 MDP5 at 60 Hz, and brings up the Adreno 512 hardware + `LavenderGPU` IOKit service with native Smartisan-signed `a512_zap` firmware.

---

## Completed Phases (0–5B)

- **Phase 0 — Hardware capture & baseline CI:** Live FDT, GPT, `dmesg`, firmware blobs (`a512_zap.*`, `wlanmdsp.mbn`, `bdwlan.*`), and partition backups captured; documented in [`docs/HARDWARE-OSBORN.md`](HARDWARE-OSBORN.md).
- **Phase 1 — Bare-metal shim & display:** `BOARD_OSBORN` (`1080×2160`, `[0x80000000, ...)` guard, `resources/osborn_dtb.bin`, `tools/sign_avb1.py` AVB 1.0 signing) booted from `recovery` and displayed the Apple logo at `0x9d400000`.
- **Phase 2 — XNU 8796 + USB CDC-NCM:** Booted read-only with `[0xB0000000, 0x100000000)` (`1.25 GiB`), `cpus=4`, `sweetusb=3`, `sweetusbhold=1`; CDC-NCM (`192.168.7.2`) + UDP 5140 live logs stable past 180 s.
- **Phase 3 — eMMC ADMA2 + HFSX root & `SpringBoard`:** Booted `22208 MiB` HFSX `userdata` with `sweetemmc_mode=2`, `lavgpu=0`, `sweetfb_mdp=0`; completed `DataMigration`, sustained `38,238 KiB/s` ADMA2 reads, and reached `1080×2160` `SpringBoard` lock screen (`SWEET FB: swap 10..17`).
- **Phase 4 — Touch (`synaptics_dsx@4b` QUP4) & Physical Buttons:** Added `xnu/patches/0800-osborn-keys-and-synaptics-touch.patch` (CI Run `49617287782`) and enabled `sweetbattery=1` for `osborn` in `shim/build.sh`. Verified Power (`KPDPWR`), Vol+ (`RESIN`), Vol- (TLMM SOUTH GPIO 42), Smart Key/Home (TLMM SOUTH GPIO 44), and QUP4 `synaptics_dsx@4b` multi-touch (`TLMM NORTH GPIO 14/15`, `err=0`, `1080×2160` 1:1 under `sweetouchflip=0`).
- **Phase 5A — MDP5 60 Hz Double-Buffered Scanout:** Verified smooth SDM660 MDP5 60 Hz hardware double-buffered scanout (`sweetfb_hz=60`, `lavgpu=0`) across Lock Screen, Home Screen, Control Center, and Settings.
- **Phase 5B — Adreno 512 Hardware & `LavenderGPU` Service:** Replaced Xiaomi-signed `a512_zap` with `osborn`'s native Smartisan-signed `a512_zap.{mdt,b02}` via reversible `LAVUPD01` (`osborn-gpu-zap.upd`). Passed all GPU hardware gates (`init_image/mem_setup/auth_and_reset: ret 0 res 0`, GX GDSC ON, 160 MHz PLL, SMMU CB4 `64-bit+UCHE ready`, `TRUST 00000000`, `LavenderGPU: service started`).

---

## Next Milestones (Phases 5C–6+)

### Phase 5C — Userland GLES (`sweetgl.dylib`) & Cleanup (In progress, P0)

1. Mesa `26.3.0-rc2` Freedreno `FD512` + `sweet_drm` + EAGL shim ([`tools/sweetgl/`](../tools/sweetgl/), [`.github/workflows/sweetgl.yml`](../.github/workflows/sweetgl.yml), `e06d4c9`–`5b02b13`) is in-tree and built by CI Run `49717406022` (`sweetgl.dylib`, `19.2 MiB`).
2. Complete on-device `backboardd` GLES verification on `osborn` using `osborn-sweetgl-stage-v3.bin` without `lavinject=-`.
3. Restore `local-dump/backup/system_16m_orig.bin` to `system+16MiB` after `LAVUPD01` testing if cleaning up update blobs.

### Phase 6 — WCN3990 Wi-Fi & Persistent SSH (P1)

1. Stage `osborn`'s `wlanmdsp.mbn`, `bdwlan.*`, and `Data.msc` from `modem` and validate SDM660 MSS PIL + GLINK/QRTR + WCN3990 (`0x18800000`) `en0` / `Apple80211` bring-up (`sweetwlan=4 sweetmodem=3`).
2. Stage `sweet-ssh.py` static `configd` `ue0` configuration in the HFSX rootfs so `192.168.7.2` remains reachable after `SpringBoard` boots.

### Touch Optimization (Optional, P2)

- Reduce QUP4 bit-bang I2C `sda_release` timeout latency (`126–320 ms` frame time) or migrate to hardware QUP4 I2C.

### Future Research (P2)

- **Audio:** `max98927@3a` on QUP2 (`0x0c176000`, reset GPIO 43) + PM660L analog codec (`0xf000`) + ADSP.
- **Bluetooth & Camera:** WCN3990 BT UART (`bt_wcn3990`) and camera sensors.
- **Daily driver:** Not a goal (permissive AMFI/sandbox, no SEP, no cellular).
