# Roadmap (`osborn` / Smartisan Nut Pro 2)

Phases 0–3 on `osborn` are complete: the device boots an AVB 1.0 self-signed `recovery` shim into XNU 8796 (`[0xB0000000, 0x100000000)` 1.25 GiB), mounts the `22208 MiB` HFSX root from `userdata` via ADMA2 (`~38 MiB/s`), runs USB CDC-NCM networking, and reaches the `1080×2160` `SpringBoard` lock screen.

---

## Completed Phases (0–3)

- **Phase 0 — Hardware capture & baseline CI:** Live FDT, GPT, `dmesg`, firmware blobs (`a512_zap.*`, `wlanmdsp.mbn`, `bdwlan.*`), and partition backups captured; documented in [`docs/HARDWARE-OSBORN.md`](HARDWARE-OSBORN.md).
- **Phase 1 — Bare-metal shim & display:** `BOARD_OSBORN` (`1080×2160`, `[0x80000000, ...)` guard, `resources/osborn_dtb.bin`, `tools/sign_avb1.py` AVB 1.0 signing) booted from `recovery` and displayed the Apple logo at `0x9d400000`.
- **Phase 2 — XNU 8796 + USB CDC-NCM:** Booted read-only with `[0xB0000000, 0x100000000)` (`1.25 GiB`), `cpus=4`, `sweetusb=3`, `sweetusbhold=1`; CDC-NCM (`192.168.7.2`) + UDP 5140 live logs stable past 180 s.
- **Phase 3 — eMMC ADMA2 + HFSX root & `SpringBoard`:** Booted `22208 MiB` HFSX `userdata` with `sweetemmc_mode=2`, `lavgpu=0`, `sweetfb_mdp=0`; completed `DataMigration`, sustained `38,238 KiB/s` ADMA2 reads, and reached `1080×2160` `SpringBoard` lock screen (`SWEET FB: swap 10..17`).

---

## Next Milestones (Phases 4–6+)

### Phase 4 — Touch (`synaptics_dsx@4b` QUP4) & Physical Buttons (P0)

1. **Physical buttons (`sweetkeys`):**
   - `osborn` hardware mapping differs from `lavender`:
     - Power = PM660 PON `kpdpwr` (same)
     - **Volume Up** = PM660 PON `resin` (remapped from `lavender` Vol-)
     - **Volume Down** = **TLMM GPIO 42** (`0x2a`, active-low, pull-up)
     - Smart Key (optional) = TLMM GPIO 44 (`0x2c`, active-low, pull-up)
2. **Touch (`synaptics,dsx-i2c`):**
   - BLSP1 **QUP4** I2C (`0x0c178000`, IRQ SPI `0x62` / 98, TLMM `gpio14`/`gpio15`) at slave address **`0x4b`**.
   - IRQ GPIO `67`, reset GPIO `66` (verify incell BOE TD4310 reset GPIO `53` sequencing).
   - Coordinate geometry `1080×2160` with `synaptics,x-flip` / `synaptics,y-flip` verification.
   - Fix `tools/mkadt.py` unreachable `elif board == 'osborn':` branch so ADT emits `synaptics-touchscreen` on QUP4 `0x0c178000` (`0x4b`) instead of inheriting `lavender`'s `novatek-touchscreen`.
3. **Persistent SSH over USB (`sweet-ssh.py`):**
   - Stage `sweet-ssh.py` static `configd` `ue0` configuration in the HFSX rootfs so `192.168.7.2` remains reachable after `SpringBoard` boots.

### Phase 5 — Adreno 512 GPU & MDP5 60 Hz Scanout (P1)

1. **Adreno 512 (`LavenderGPU` + `sweetgl.dylib`):**
   - Verify `a512_zap.{b00,b01,b02,elf,mdt}` + `a530_{pfp,pm4}.fw` loading on `osborn` (`0x05000000`) with `[0xB0000000, 0x100000000)` RAM layout and carve-out clearances.
2. **MDP5 hardware double-buffered scanout (`sweetfb_mdp=1 sweetfb_hz=60`):**
   - Verify SDM660 MDP5 SSPP + `CTL0` `CTL_FLUSH` vsync sync on the BOE TD4310 `1080×2160` panel.

### Phase 6 — WCN3990 Wi-Fi (P1)

- Stage `osborn`'s `wlanmdsp.mbn`, `bdwlan.*`, and `Data.msc` from `modem` and validate SDM660 MSS PIL + GLINK/QRTR + WCN3990 (`0x18800000`) `en0` / `Apple80211` bring-up (`sweetwlan=4 sweetmodem=3`).

### Future Research (P2)

- **Audio:** `max98927@3a` on QUP2 (`0x0c176000`, reset GPIO 43) + PM660L analog codec (`0xf000`) + ADSP.
- **Bluetooth & Camera:** WCN3990 BT UART (`bt_wcn3990`) and camera sensors.
- **Daily driver:** Not a goal (permissive AMFI/sandbox, no SEP, no cellular).
