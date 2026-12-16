# Smartisan Nut Pro 2 (`osborn` / `OS105`) Hardware Profile

All addresses, interrupts, GPIOs, reserved-memory regions, and partition layouts below were captured directly from the target device (`serial: 36b5cab2`, booted in TWRP root) in `local-dump/` (`osborn_fdt.dtb`, `/proc/cmdline`, `dmesg`, `mmcblk0` primary GPT, `boot.img`, `recovery.img`, and `modem`/`system` read-only mounts). No guessed values are included.

---

## 1. Device & Bootloader Summary

| Item | Smartisan Nut Pro 2 (`osborn`) | Redmi Note 7 (`lavender`) Baseline | Delta / Impact |
| --- | --- | --- | --- |
| Model / Codename | `OS105` / `osborn` | `lavender` | Target device |
| SoC | Qualcomm **SDM660** (`qcom,sdm660-qrd`) | Qualcomm SDM660 (`qcom,sdm660-mtp`) | Same SoC family |
| DTB `model` | `Qualcomm Technologies, Inc. SDM 660 PM660 + PM660L QRD` | SDM660 MTP | QRD variant |
| `qcom,msm-id` | `<0x13d 0x0>` | `<0x13d 0x0>` | Identical |
| `qcom,board-id` | `<0x1000b 0x0>` | `<0x20008 0x0>` | **Must update** in `check_payload.py` & `resources/osborn_dtb.bin` |
| `qcom,pmic-id` | `<0x1001b 0x101011a 0x0 0x0 0x1001b 0x201011a 0x0 0x0>` | PM660 + PM660L | Same PMIC pair |
| RAM | **4 GB** (`MemTotal: 3835688 kB`; DTB 4068.75 MiB) | 3 GB / 4 GB | Physical base differs (see §3) |
| Flash | **64 GB eMMC 5.1** (Samsung `DH6DMB`, `58.2 GiB`) | 32 GB / 64 GB eMMC 5.1 | Same eMMC 5.1 (`sdhci`) path |
| Bootloader | Qualcomm UEFI ABL (`kernel:uefi`) | Qualcomm UEFI ABL | `max-download-size`: `536870912` (512 MiB); `fastboot boot` returns `FAILED (remote: 'unknown command')`; `fastboot oem reboot-edl` & `oem reboot-recovery` supported; locked ABL uses AVB 1.0 `BootSignature` (`ca=True`, `SKI`/`AKI`, `sha1WithRSAEncryption` cert, `sha256WithRSAEncryption` sig, `os_version=0x10040129`); **Power + Vol Up = Fastboot**, **Power + Vol Down = Recovery** |
| Stock `boot.img` | `header_version=0`, `page_size=4096`, `kernel_addr=0x00008000`, `ramdisk_addr=0x01000000`, `tags_addr=0x00000100` | `header_version=0`, `page_size=4096` | 3 appended DTBs; entry `[1]` (`off=0xa9e721`, `343,674` B) is `msm-id=<0x13d> board-id=<0x1000b>` |
| TWRP `recovery.img` | `header_version=0`, `page_size=4096` | `header_version=0`, `page_size=4096` | 2 appended DTBs; entry `[1]` (`off=0xc7f329`, `343,817` B) is `msm-id=<0x13d> board-id=<0x1000b>` |
| Live `/sys/firmware/fdt` | `344,640` bytes (`msm-id=<0x13d> board-id=<0x1000b>`) | — | `/chosen/linux,initrd-start = 0x83400000`, `initrd-end = 0x84057b03` |

> **Stock `boot.img` command line:**
> `console=ttyMSM0,115200,n8 androidboot.console=ttyMSM0 earlycon=msm_serial_dm,0xc170000 androidboot.hardware=qcom user_debug=31 msm_rtb.filter=0x37 ehci-hcd.park=3 lpm_levels.sleep_disabled=1 sched_enable_hmp=1 sched_enable_power_aware=1 service_locator.enable=1 swiotlb=1 androidboot.configfs=true androidboot.usbcontroller=a800000.dwc3 buildvariant=user`

---

## 2. CPU, GICv3 & Timers

| Block | `osborn` Live FDT / `dmesg` | Notes |
| --- | --- | --- |
| Silver cluster (4× A53) | `/cpus/cpu@0..3`, `reg = 0x0..0x3`, `enable-method = "psci"` | **Must stay parked** (`TGran16 == 0`) |
| Gold cluster (4× A73) | `/cpus/cpu@100..103`, `reg = 0x100..0x103`, `enable-method = "psci"` | Used by XNU (`cpus=4`, `0x100..0x103`) |
| ISA (`cpuinfo`) | `fp asimd evtstrm aes pmull sha1 sha2 crc32` (ARMv8.0-A, **no LSE**) | Same `-mcpu=cortex-a53` constraint |
| PSCI | `/psci`: `compatible = "arm,psci-1.0"`, `method = "smc"` | Identical to `lavender` |
| GICv3 Distributor | `/soc/interrupt-controller@17a00000`: `0x17a00000`, size `0x10000` | Identical to `lavender` |
| GICv3 Redistributor | `0x17b00000`, size `0x100000`, `redistributor-stride = 0x20000` | Identical to `lavender` |
| Architected timer frame | `/soc/timer@17920000`: `0x17920000`, size `0x1000`, `clock-frequency = 19,200,000` (`0x124f800`) | Identical (`19.2 MHz`) |

---

## 3. RAM Layout & `/reserved-memory` (Critical Difference vs `lavender`)

### Physical Memory Banks (`/memory`)

- Bank 0: `[0x80000000, 0x100000000)` (`2048.00 MiB`)
- Bank 1: `[0x100000000, 0x17e4c0000)` (`2020.75 MiB`)
- **Total:** `4068.75 MiB` starting at **`0x80000000`**. Unlike `lavender` (`0x40000000` base), **`osborn` has no RAM in `[0x40000000, 0x80000000)`**.

### Reserved Memory Table (`/reserved-memory` & `dmesg`)

| Node | Physical Range | Size | Attributes / `dmesg` Status |
| --- | --- | --- | --- |
| `wlan_msa_guard@85600000` | `[0x85600000, 0x85700000)` | 1 MiB | `removed-dma-pool`, **`no-map`** |
| `wlan_msa_mem@85700000` | `[0x85700000, 0x85800000)` | 1 MiB | `removed-dma-pool`, **`no-map`** |
| `removed_regions@85800000` | `[0x85800000, 0x88f00000)` | 55 MiB | `removed-dma-pool`, **`no-map`** (TZ/Hyp/XPU) |
| `modem_fw_region@8ac00000` | `[0x8ac00000, 0x92a00000)` | 126 MiB | `removed-dma-pool`, **`no-map`** |
| `adsp_fw_region@92a00000` | `[0x92a00000, 0x94800000)` | 30 MiB | `removed-dma-pool`, **`no-map`** |
| `pil_mba_region@94800000` | `[0x94800000, 0x94a00000)` | 2 MiB | `removed-dma-pool`, **`no-map`** |
| `cdsp_fw_region@94a00000` | `[0x94a00000, 0x95000000)` | 6 MiB | `removed-dma-pool`, **`no-map`** |
| `splash_region@9d400000` | `[0x9d400000, 0x9f800000)` | 36 MiB | `cont_splash_mem` (ABL active framebuffer) |
| `venus_fw_region` | `[0x9f800000, 0xa0000000)` | 8 MiB | `shared-dma-pool`, `reusable` (CMA) |
| `ramoops_mem@ac000000` | `[0xac000000, 0xac200000)` | 2 MiB | `removed-dma-pool`, **`no-map`** |
| `adsp_region` | `[0xf5800000, 0xf6000000)` | 8 MiB | `shared-dma-pool`, `reusable` (CMA) |
| `qseecom_region` | `[0xf6000000, 0xf7400000)` | 20 MiB | `shared-dma-pool`, `reusable` (CMA) |
| `secure_region` | `[0xf7400000, 0xfd000000)` | 92 MiB | `shared-dma-pool`, `reusable` (CMA) |
| `linux,cma` | `[0xfd000000, 0xffc00000)` | 44 MiB | `shared-dma-pool`, `reusable` (CMA) |

### Impact on XNU & Shim Memory Map

- **`lavender`'s `[0x42000000, 0x84000000)` + `[0xA2000000, 0xE0000000)` layout CANNOT be reused as-is:**
  1. `[0x42000000, 0x80000000)` does not exist in `osborn` `/memory`.
  2. `[0xA2000000, 0xE0000000)` crosses `osborn`'s `ramoops_mem@ac000000` (`[0xac000000, 0xac200000)`, `no-map`).
- **Safe `osborn` XNU physical RAM layout:**
  - ABL loads the kernel near `0x80008000` and initrd at `[0x83400000, 0x84057b03)`.
  - Above `ramoops_mem` (`0xac200000`), **`[0xB0000000, 0x100000000)`** (`1.25 GiB`, strictly `< 4 GiB`) is **completely contiguous and free of any `no-map` / TZ / XPU / modem / splash / ramoops carve-outs**, while also satisfying 32-bit DMA guards (`pa + size <= 0x100000000ULL` in XNU patches `0062`/`0093`/`0153`/`0739`).
  - Note: Check `shim/mmu.c` (`16 GiB` L2 table covers up to `0x400000000`) and `xnu/patches/0711-lavender-dual-bank-ram.patch` (`LAV_RAM_HOLE_*` / `start.s` cap is inactive when `PHYS_BASE >= 0xB0000000`).

---

## 4. Display & MDP5

| Property | `osborn` Value | Notes |
| --- | --- | --- |
| Continuous splash base | **`0x9d400000`** (`splash_region@9d400000`, 36 MiB) | Identical to `lavender` |
| Active panel (`cmdline`) | `qcom,mdss_dsi_boe_td4310_fhd_video` | Single DSI video mode, burst mode, 60 Hz |
| Resolution | **1080 × 2160** (`0x438 × 0x870`) | `lavender` is 1080 × 2340; **must update** `BOARD_PANEL_H`, `mkadt.py`, `SweetFramebuffer`, `SweetSurface` |
| Stride / Pixel format | **4320 bytes** (`1080 * 4`), `a8r8g8b8` (`fb0` registered `1080x2160`) | Identical stride & pixel format |
| Backlight control | `bl_ctrl_wled` (`pm660l@3/qcom,leds@d800`) | — |
| Panel GPIOs | Reset: TLMM `53` (`0x35`), TE: TLMM `59` (`0x3b`) | From `mdss_dsi_ctrl0@c994000` |
| `mdss_mdp@c900000` | `mdp_phys`: `0x0c900000` (`0x90000`), `vbif_phys`: `0x0c9b0000` (`0x1040`), reg-offset `0x1000` -> **`0x0c901000`**, IRQ SPI `0x53` (83) | Same SDM660 MDP5 block |
| MDP5 CTL / SSPP offsets | `CTL`: `0x2000, 0x2200, 0x2400, 0x2600, 0x2800`; `VIG`: `0x5000, 0x7000`; `DMA`: `0x25000, 0x27000, 0x29000`; `CURSOR`: `0x35000`; `INTF`: `0x6b000..0x6c800` | Verified in `dmesg` (`vig` num 0/1, `dma` num 6/7/12, `cursor` num 10) |
| `mdss_dsi_ctrl0@c994000` | `dsi_ctrl 0x0c994000`, `dsi_phy 0x0c994400`, `mmss_misc 0x0c828000` | Identical SDM660 DSI0 |

---

## 5. eMMC (SDCC v5) & GPT Partition Table

- Controller `/soc/sdhci@c0c4000`: `hc_mem 0x0c0c4000` (`0x1000`), `cmdq_mem 0x0c0c5000` (`0x1000`), `hc_irq` GIC SPI `0x6e` (**110**), `pwr_irq` SPI `0x70` (112), 8-bit bus (`HS400_1p8v` in Linux), GCC `0x00100000`.
- eMMC device (`dmesg`): Samsung `DH6DMB`, `122,142,720` sectors × 512 B = `62,537,072,640` bytes (`58.2 GiB`). Primary GPT Header & Array CRC32 both verified valid.

### Key Partitions (`local-dump/gpt.txt`)

| Idx | Name | Start LBA | End LBA | Sectors | Size | Role / Constraints |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 1 | `xbl` | 131072 | 138239 | 7168 | 3.50 MiB | **DO NOT TOUCH** |
| 6 | `fsg` | 149504 | 153599 | 4096 | 2.00 MiB | Baseband backup (**backed up**, DO NOT TOUCH) |
| 9 | `boot` | 393216 | 524287 | 131072 | **64.00 MiB** | Stock Android boot (**backed up**, keep for Android fallback) |
| 10 | `recovery` | 524288 | 655359 | 131072 | **64.00 MiB** | TWRP / fallback boot target (**backed up**) |
| 16 | `modem` | 735232 | 960511 | 225280 | 110.00 MiB | Contains `wlanmdsp.mbn`, `bdwlan.*`, `Data.msc` |
| 18 | `abl` | 993280 | 995327 | 2048 | 1.00 MiB | **DO NOT TOUCH** (**backed up**) |
| 33 | `modemst1` | 1441816 | 1445911 | 4096 | 2.00 MiB | Baseband (**backed up**, DO NOT TOUCH) |
| 34 | `modemst2` | 1445912 | 1450007 | 4096 | 2.00 MiB | Baseband (**backed up**, DO NOT TOUCH) |
| 35 | `persist` | 1450008 | 1515543 | 65536 | 32.00 MiB | Calibration (**backed up**, DO NOT TOUCH) |
| 42 | `vbmeta` | 1573120 | 1573247 | 128 | 64.0 KiB | Verified boot metadata (**backed up**) |
| 43 | `system` | 1703936 | 9043967 | 7340032 | **3.50 GiB** | `SANTONILOG1` persistent log ring (sectors `0..8192`) |
| 44 | `cache` | 9043968 | 9568255 | 524288 | 256.00 MiB | — |
| 48 | `ramdump` | 10092544 | 23724031 | 13631488 | 6.50 GiB | Merged into `logic_data` by Smartisan Android (`dm-1`) |
| 49 | `userdata` | 23724032 | 122142686 | 98418655 | **46.93 GiB** | Target `emmcroot0` for HFSX iOS root (`50,390,351,360` B; note `lavender`'s `22208 MiB` image fits easily) |

---

## 6. USB (DWC3) & UART

| Block | `osborn` Address / IRQ | Notes |
| --- | --- | --- |
| USB3 wrapper (`ssusb@a800000`) | `core_base 0x0a800000` (`0xfc100`), `ahb2phy_base 0x0c016000` (`0x400`) | Identical to `lavender` |
| DWC3 core (`dwc3@a800000`) | `0x0a800000` (`0xc8d0`), IRQ SPI `0x83` (131) | Identical to `lavender` |
| QUSB2 HS PHY (`qusb@c012000`) | `0x0c012000` (`0x180`), `qcom,major-rev = 1`, `phy_type = "utmi"` | Identical to `lavender` |
| QMP SS PHY (`ssphy@c010000`) | `0x0c010000` (`0xe18`), `qcom,usb-ssphy-qmp-v2` | Identical to `lavender` |
| GCC (`clock-controller@100000`) | `0x00100000` (`0x94000`) | Identical to `lavender` |
| Debug UART (`serial@0c170000`) | `0x0c170000` (`0x1000`), IRQ SPI `0x6c` (108), `earlycon=msm_serial_dm,0xc170000` | — |

---

## 7. PMIC, SPMI v3, RTC & Physical Buttons

### SPMI & PMIC

- SPMI arbiter v3 (`/soc/qcom,spmi@800f000`):
  - `core`: `0x0800f000` (`0x1000`)
  - `chnls`: `0x08400000` (`0x1000000`)
  - `obsrvr`: `0x09400000` (`0x1000000`)
  - `intr`: `0x0a400000` (`0x220000`)
  - `cnfg`: `0x0800a000` (`0x3000`)
  - `qcom,ee = 0`, `periph_irq` SPI `0x146` (326)
- PMICs: `pm660@0` (`SID 0`), `pm660@1` (`SID 1`), `pm660l@2` (`SID 2`), `pm660l@3` (`SID 3`).
- Fuel gauge (`pm660@0/qpnp,fg`): `fg-batt-soc@4000`, `fg-batt-info@4100`, `fg-memif@4400`.
- RTC (`pm660@0/qcom,pm660_rtc`): `rw@6000`, `alarm@6100`.
  - TWRP measurement (`local-dump/rtc.txt`): `rtc0/since_epoch = 3479` at host UTC `1797350511` (`sweetrtcoff = 1797347032`; note low raw value suggests `rtc0` may reset if battery/power is disconnected, so re-measure before final shim builds).
- Reset / Power-off: `restart@10ac000` (`0x010ac000`), IMEM `restart_reason` `0x146bf65c` (`0x146bf000 + 0x65c`).

### Physical Buttons (Major Difference vs `lavender`)

| Button | `osborn` Hardware Mapping | `lavender` Mapping | Adaptation Needed (Phase 4) |
| --- | --- | --- | --- |
| **Power** | PM660 PON `kpdpwr` (`pon_1`, `linux,code=0x74`) | PM660 PON KPDPWR | Same |
| **Volume Up** | PM660 PON `resin` (`pon_2`, `linux,code=0x73`) | PM660L GPIO7 (`gpio@c600`) | **Remap** `resin` from Vol- to **Vol+** |
| **Volume Down** | `/soc/gpio_keys/vol_dn`: **TLMM GPIO 42** (`0x2a`, active-low `flags=1`, pull-up, `linux,code=0x72`) | PM660 PON RESIN | **Poll TLMM GPIO 42** (`0x03000000`) instead of PON RESIN |
| **Smartisan Smart Key** | `/soc/gpio_keys/smart`: **TLMM GPIO 44** (`0x2c`, active-low `flags=1`, pull-up, `linux,code=0x2fe`) | N/A | Optional extra key on left side |

---

## 8. Touchscreen IC & I2C Bus (Major Difference vs `lavender`)

| Property | `osborn` Hardware | `lavender` Baseline | Adaptation Needed (Phase 4) |
| --- | --- | --- | --- |
| Touch IC | **Synaptics DSX (`synaptics,dsx-i2c`)** at `4-004b` (`dmesg`: FW ID `2778329`) | Novatek NT36672A | **Rewrite / add Synaptics RMI4/DSX driver** |
| I2C Controller | `/soc/i2c@c178000` (BLSP1 **QUP4**) | `/soc/i2c@c175000` (QUP1) | Base **`0x0c178000`** (`0x600`), IRQ SPI `0x62` (98 / INTID 130) |
| I2C Pins / Clock | TLMM `gpio14`, `gpio15` (`blsp_i2c4`), `19.2 MHz` in / `400 kHz` out | QUP1 (`gpio2`/`3`) | Update QUP4 base/pins/clocks |
| I2C Slave Address | **`0x4b`** | `0x62` | Update slave address |
| IRQ GPIO | **TLMM GPIO 67** (`0x43`, flags `0x2008`, active-low) | TLMM GPIO 67 | Same IRQ GPIO (`67`) |
| Reset GPIO | TLMM **GPIO 66** (`ts_mux` / `pmx_ts_rst_active`), panel incell reset **GPIO 53** | TLMM GPIO 66 | Same (`66`), verify incell TD4310 sequencing |
| Orientation / Geometry | `synaptics,x-flip`, `synaptics,y-flip`; panel **1080 × 2160** | 1080 × 2340 | Update `SweetHID` height to `2160` & check axis flip |

---

## 9. GPU (Adreno 512), Wi-Fi (WCN3990) & Modem

| Subsystem | `osborn` Node / Hardware | Local Firmware Captured (`local-dump/firmware/`, NOT in git) |
| --- | --- | --- |
| Adreno 512 GPU | `/soc/qcom,kgsl-3d0@5000000`: `0x05000000` (`0x40000`), IRQ SPI `0x12c` (300), `qcom,chipid = 0x5010200`, `kgsl-iommu` `0x05040000`, `gpu-sdm660` `0x05065000` | `system/etc/firmware/a512_zap.{b00,b01,b02,elf,mdt}`, `a530_pfp.fw`, `a530_pm4.fw` |
| WCN3990 Wi-Fi / BT | `/soc/qcom,icnss@18800000` (`membase 0x18800000`, `0x800000`), `/bt_wcn3990` (`qca,wcn3990`), `/soc/slim@15240000/wcn3990` | `modem/image/wlanmdsp.mbn` (`3,701,284` B), `bdwlan.*`, `Data.msc` (`392,390` B) |
| Modem & GLINK/SMEM | `/soc/qcom,mss@4080000` (`0x04080000`), `smem@86000000` (`0x200000`), `glink-rpm-native-xprt@778000` | `modem/image/modem.{b00..b28,mdt}` listed in `modem_ls.txt` |
| Audio (future reference) | `/soc/i2c@c176000/max98927@3a` (`maxim,max98927L`, reset GPIO 43), `pm660l@3/analog-codec@f000` | — |

---

## 10. Bring-up Status & Phase Delta Summary

- **Phase 0 (Completed):** Hardware capture, `boot`/`recovery`/`abl`/baseband backups, `osborn_fdt.dtb` & GPT analysis, `docs/HARDWARE-OSBORN.md` authored, baseline CI Run `49585604955` green.
- **Phase 1 (Completed on-device):** AVB 1.0 self-signed bare-metal shim booted from `recovery` on `osborn` (`0x9d400000`, 1080×2160, stride 4320):
  - `SELF=0x80080000`, `DTB=0x83200000`, `RAMBASE=0x80000000`, `RAMSIZE=0x80000000`
  - Silver (`MIDR=0x51AF8014`, `TGran16=0`) -> PSCI `CPU_ON` Gold (`MIDR=0x51AF8002`, `MPIDR=0x100`, `TGran16=1`)
  - `GICD=0x12`, `GICR=0x17B80000` (`waker=0`), `ICC grpen1=1`, `INITRD=0x83400000..0x83400057`, centered Apple logo displayed cleanly.
- **Phase 2 (Completed on-device):** XNU 8796 booted from `recovery` (`local-dump/osborn-phase2-xnu-signed.img`) with `PHYS_BASE=0xB0000000` / `MEM_SIZE=0x50000000` (`1.25 GiB`) and `sweetusbhold=1 sweetusb=3 cpus=4 lavgpu=0 sweetfb_mdp=0 sweetemmc_mode=1 emmcrw=0 sweetlog=0 sweetkeys=0`:
  - USB CDC-NCM (`ios-sweet Sweet iOS (USB NCM)`, `192.168.7.2`) enumerated and replied to ping (`1–2 ms`).
  - Host UDP port 5140 captured live kernel logs in `local-dump/phase2-usb.log` (`[ 36.712] SWEET USB: hold 20s: DSTS 0x00837680 events 300 configured 1 ue0 rx 144 tx 33` .. `[ 86.284] ue0 rx 250 tx 39 frames`), and on-device console reached `hold 180s: DSTS 0x0083bb68 events 661 configured 1 ue0 rx 484 tx 54` without panic.
- **Phase 3 (Completed on-device):** `22208 MiB` iOS 16.7.16 (`20H392`) HFSX rootfs (`ios16-root.simg` from CI Run `49598437042`, `sparse_sha256` `259bdc7a...`, HFSX `HX` v5 verified at `mmcblk0p49` offset `0x400`) streamed to `userdata` via TWRP (`local-dump/simgwrite`), booted via AVB 1.0 signed `local-dump/osborn-phase3-sw-mode2-signed.img` (`sha256 df611146...`) from `recovery` (`mmcblk0p10`) with `rd=emmcroot0 emmcrw=1 rootrw=1 cpus=4 sweetemmc_mode=2 lavgpu=0 sweetfb_mdp=0 sweetfb_hz=30 sweetfb_stayon=1 sweetfb_noconsole=1 sweetouchi2c=0 sweetkeys=0 sweetlog=0 sweetusb=3`:
  - First-boot `DataMigration` completed and `SpringBoard` rendered the `1080×2160` iOS 16.7.16 lock screen (`local-dump/phase3-usb.log`: `[ 1175.050] SWEET FB: display on`, `[ 1175.093] SWEET FB: swap 10 layer 0 surface 3 1080x2160 fmt 0x42475241 bpr 4352`).
  - eMMC ADMA2 sustained `38238 KiB/s` (`[ 1198.987] WHYRED SDHCI: ADMA2 read #40960: 128 blocks in 1898 us; total 2182419 KiB in 57073 ms = 38238 KiB/s`).
  - `SpringBoard` Lock Screen bring-up completed `SWEET FB: swap 10`..`swap 17` (`t=1175..1200s`), after which `192.168.7.2` ARP expired (expected without `sweet-ssh.py`'s `configd` static `ue0` config) while the USB CDC-NCM link remained `Up`.
- **Phase 4 (Completed on-device):** Appended `xnu/patches/0800-osborn-keys-and-synaptics-touch.patch` (CI Run `49617287782`, kernel SHA-256 `fc5bdb81...`), enabled `sweetbattery=1` for `osborn` in `shim/build.sh`, and booted `local-dump/osborn-phase4-touch-keys-signed.img` (`SHA-256 74d3f4ae...`):
  - Physical buttons (`Power`=PM660 PON `KPDPWR`, `Vol+`=PM660 PON `RESIN`, `Vol-`=TLMM SOUTH GPIO 42, `Smart Key`/Home=TLMM SOUTH GPIO 44) confirmed working on-device.
  - QUP4 `synaptics_dsx@4b` bit-bang I2C (`TLMM NORTH GPIO 14 SDA / GPIO 15 SCL`) multi-touch verified with `err=0` at `1080×2160` and 1:1 touch coordinates under `sweetouchflip=0` (observed `129–305 ms` bit-bang frame latency due to slave-owned `sda_release` timeouts; fixed in [`xnu/patches/0801-osborn-touch-fast-i2c.patch`](../xnu/patches/0801-osborn-touch-fast-i2c.patch) and verified on-device via `local-dump/osborn-phase5-fasttouch-signed.img` / kernel `a97edd7d...`: `OSBORN TOUCH: 10s frames 672 err 0 avg 2613 us max 2963 us events 90 irq 7 rise 0 us`, capturing 8 ms taps and smooth swipes).
- **Phase 5A (Completed on-device):** Verified SDM660 MDP5 60 Hz hardware double-buffered scanout (`local-dump/osborn-phase5-mdp60-signed.img`, `SHA-256 9d0db270aecf8c721639bfbbbb8b5a1c7cf34d8da2ab6f30d05aa578f7b0ef51`, `sweetfb_hz=60`, `sweetfb_mdp` enabled, `lavgpu=0`): smooth 60 Hz double-buffered scanout across Lock Screen, Home Screen, Control Center, and Settings with no tearing, ghosting, or black screen (`grep -i hfs /proc/filesystems` in TWRP also confirmed `no-hfs-in-twrp`).
- **Phase 5B (Completed on-device — Adreno 512 hardware & `LavenderGPU` service):** Replaced `lavender`'s Xiaomi-signed `a512_zap.{mdt,b02}` (which failed with `init_image: ret ffffffc4`) with `osborn`'s native Smartisan-signed `a512_zap.mdt` (`6684` B) + `a512_zap.b02` (`4900` B) via reversible `LAVUPD01` (`DELETE` + `WRITE`, `osborn-gpu-zap.upd`, with `system+16MiB` backed up to `local-dump/backup/system_16m_orig.bin`). Booting `osborn-phase5-gpu-mdp60-signed.img` (`lavgpu=30 lavgpudelay=3 lavgpuclk=160 lavinject=- sweetfb_hz=60`) passed every GPU hardware gate: GX GDSC ON (`0xa0222000`), PLL locked `160 MHz`, `init_image/mem_setup/auth_and_reset: ret 0 res 0`, SMMU 64-bit CB4, `a530_pm4`/`a530_pfp` microcode, `CP_ME_INIT`/`MEM_WRITE`/`svc-unsecure` consumed, `SMR0 80000000 TRUST 00000000 VBIF 00000003/00000009, 64-bit+UCHE ready`, and `LavenderGPU: service started` (`alive 0..14`).
- **Phase 5C (Completed on-device — Mesa `FD512` `sweetgl.dylib` hardware rendering):** Added Mesa `26.3.0-rc2` Freedreno `FD512` + `sweet_drm` + EAGL shim ([`tools/sweetgl/`](../tools/sweetgl/), [`.github/workflows/sweetgl.yml`](../.github/workflows/sweetgl.yml), commits `e06d4c9`–`5b02b13`) with `copy_surface` fallback for non-imported textures (`A008`/`LA08`/`RGhA`/`BGRA`), GPU render-target allocation (`resource_create`) for offscreen `fourcc != 0` `attachImage` surfaces, and CPU-backed `fourcc == 0` `attachImage` bitmap copy. Staged `sweetgl.dylib` v3 (CI Run `49717406022`, `19,213,792` B, CRC `0x1a2b2d84`, SHA-256 `e5833fc5...`) via `SWEETUPD1` (`local-dump/osborn-sweetgl-stage-v3.bin`) and booted `local-dump/osborn-phase5c-sweetgl-signed.img` (without `lavinject=-`), followed by `local-dump/osborn-phase5-fasttouch-signed.img` (`0801`, CI kernel `a97edd7d...`). Verified on-device: `LAVUPD` updated `/usr/lib/sweetgl.dylib`, `LavenderGPU` `1768` streams (`alive 13`), `15.3–15.4 flushes/s`, `finish avg 2.8–6.6 ms`, zero `kernel import failed` / `copy error`, `OSBORN TOUCH` `2.61 ms avg / 2.96 ms max` (`672` frames / 10 s, `rise 0 us`), and clean Lock Screen, Home Screen, Settings (icons, text, iCloud avatar), and Control Center rendering.
- **Phase 6 (In progress — WCN3990 Wi-Fi & MSS Modem):** Audited `osborn_fdt.dts` and `gpt.txt`: SDM660 MSS (`0x04080000` / `0x8ac00000` / `0x94800000`), SMEM (`0x86000000`), and WCN3990 `icnss` (`0x18800000`, `0x85700000`, ANOC2 SIDs `0x1a00`/`0x1a01`) match `lavender`, while `osborn`'s `modem` FAT16 partition sits at GPT **LBA `735232`** (`110 MiB`, vs `lavender`'s hardcoded `786432` / 49-sector FAT). Added [`xnu/patches/0802-osborn-modem-gpt-and-fat16.patch`](../xnu/patches/0802-osborn-modem-gpt-and-fat16.patch) to resolve `"modem"` dynamically via `gpt_lookup()` and validate generic FAT16 BPBs before testing `sweetmodem=3 sweetwlan=4`.
