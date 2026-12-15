# Hardware and constraints

This repository targets the **Smartisan Nut Pro 2 (`osborn` / `OS105`)**, Qualcomm **SDM660 / Snapdragon 660** (`qcom,sdm660-qrd`), built on top of the `lavender` (`lavender-ios16`) SDM660 bring-up tree.

For the full, hardware-captured `osborn` register, FDT, reserved-memory, GPIO, and GPT specification, see **[`docs/HARDWARE-OSBORN.md`](HARDWARE-OSBORN.md)**.

## Quick comparison: `osborn` vs `lavender`

| Component | Smartisan Nut Pro 2 (`osborn`) | Redmi Note 7 (`lavender` baseline) |
| --- | --- | --- |
| SoC & Board ID | SDM660 QRD (`msm-id=0x13d`, `board-id=0x1000b`) | SDM660 MTP (`msm-id=0x13d`, `board-id=0x20008`) |
| CPU | 4× Cortex-A73 Gold (`TGran16=1`, active) + 4× Cortex-A53 Silver (`TGran16=0`, parked) | Same |
| ISA / codegen | ARMv8.0-A (no LSE atomics), `-mcpu=cortex-a53` | Same |
| RAM base & XNU map | 4 GB starting at **`0x80000000`** (no RAM below `0x80000000`; `ramoops_mem@ac000000`); XNU uses **`[0xB0000000, 0x100000000)`** (`1.25 GiB`) | Base `0x40000000` |
| Flash | 64 GB Samsung `DH6DMB` eMMC 5.1 (`0x0c0c4000`, SPI 110); `userdata` `46.93 GiB` | 32/64 GB eMMC 5.1 |
| Display | BOE TD4310 **1080×2160**, stride `4320`, `a8r8g8b8`, splash `0x9d400000`, MDP5 `0x0c901000` | 1080×2340, stride `4320` |
| Touch | **Synaptics DSX** (`synaptics,dsx-i2c`) at **`0x4b`** on **BLSP1 QUP4** (`0x0c178000`, SPI 98), IRQ GPIO 67, reset GPIO 66 (panel incell reset GPIO 53) | Novatek NT36672A at `0x62` on QUP1 (`0x0c175000`, SPI 95) |
| Physical buttons | Power = PM660 PON `kpdpwr`, **Vol+ = PM660 PON `resin`**, **Vol- = TLMM GPIO 42**, Smart Key = TLMM GPIO 44 | Power = `kpdpwr`, Vol- = `resin`, Vol+ = PM660L GPIO 7 |
| Bootloader | Qualcomm UEFI ABL requiring **AVB 1.0 `BootSignature`**; **Power + Vol Up = Fastboot**, **Power + Vol Down = Recovery** | Unlocked Xiaomi ABL; Power + Vol Up = Recovery |
| GPU / Wi-Fi | Adreno 512 (`0x05000000`), WCN3990 (`0x18800000`) + SDM660 MSS (`0x04080000`) | Same SoC blocks |
| Audio | `max98927@3a` on QUP2 (`0x0c176000`, reset GPIO 43) + PM660L analog codec (`0xf000`) | PM660L analog codec + LPASS/SoundWire |

## Key constraints on `osborn`

1. **16 KiB pages (Gold cores only):** Like `lavender`, only the 4× Cortex-A73 Gold cores (`0x100..0x103`) support `TGran16=1`. The shim boots on Silver (`0x51AF8014`) and wakes Gold `0x100` (`0x51AF8002`) via PSCI before jumping to XNU.
2. **Physical RAM window (`[0xB0000000, 0x100000000)`):** `osborn` has no RAM in `[0x40000000, 0x80000000)` and reserves `[0x85600000, 0x95000000)` plus `ramoops_mem@ac000000` (`[0xac000000, 0xac200000)`, `no-map`). Using `[0xB0000000, 0x100000000)` (`1.25 GiB`) keeps XNU strictly contiguous, `< 4 GiB`, and clear of every `no-map` carve-out.
3. **AVB 1.0 signing:** Smartisan ABL rejects unsigned boot/recovery images; sign every shim image with `tools/sign_avb1.py --target /recovery`.
4. **Reference userland:** iPhone X (`D22AP`) iOS 16.7.16 (`20H392`) IPSW (not distributed in this repository).
