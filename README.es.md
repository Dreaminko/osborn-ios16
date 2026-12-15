# iOS 16 en el Smartisan Nut Pro 2 (`osborn` / 坚果 Pro 2)

Port de investigación, no comercial, de **XNU 8796** (Darwin 22 / iOS 16) y del userland de **iPhone X (D22AP) iOS 16.7.16 (`20H392`)** al **Smartisan Nut Pro 2** (`osborn` / `OS105`, Qualcomm SDM660 / Snapdragon 660), construido sobre la base SDM660 de `lavender-ios16`.

> **Estado (Fase 3 de `osborn` completada):** Arranca desde un shim autofirmado con **AVB 1.0** en la partición `recovery`, entra en **XNU 8796** usando la ventana de RAM contigua `[0xB0000000, 0x100000000)` (1,25 GiB) y alcanza la **pantalla de bloqueo `SpringBoard` `1080×2160` de iOS 16.7.16** con **4 núcleos Cortex-A73 Gold**, **eMMC ADMA2** (`~38 MB/s`), **red USB CDC-NCM** (`192.168.7.2`, ping + log del kernel en vivo por UDP 5140) y composición por software en `AppleCLCD`. **Siguientes pasos:** Fase 4 (táctil `synaptics_dsx@4b` en QUP4 y botones físicos remapeados), Fase 5 (GPU Adreno 512 + MDP5 a 60 Hz) y Fase 6 (Wi-Fi WCN3990). Es un bring-up experimental, no un teléfono de uso diario. En este repositorio no se distribuyen binarios de Apple.

---

## Qué funciona en `osborn`

| Área | Estado | Notas |
| --- | --- | --- |
| Shim y firma AVB 1.0 | **Funciona** | Shim `BOARD=osborn` (`resources/osborn_dtb.bin`, `qcom,board-id=<0x1000b 0x0>`) autofirmado con `tools/sign_avb1.py` (`BootSignature` DER ASN.1) desde `recovery` (**Power + Volumen ABAJO**) |
| Arranque XNU | **Funciona** | `xnu-8796` (`kernel.development.lavender`), Mach-O arm64, `PHYS_BASE=0xB0000000` / `MEM_SIZE=0x50000000` (1,25 GiB contiguos por debajo de 4 GiB, evitando `ramoops_mem@ac000000`) |
| CPU | **Funciona** | 4× Cortex-A73 Gold (`0x100..0x103`, páginas de 16 KiB, `TGran16=1`, `cpus=4`); los 4× Cortex-A53 Silver (`0x0..0x3`, `TGran16=0`) quedan aparcados vía PSCI |
| GICv3 / timers | **Funciona** | GIC `0x17a00000` / `0x17b00000` (`GICD=0x12`, `GICR=0x17B80000`) y timer de 19,2 MHz (`0x17920000`) |
| eMMC (SDCC v5) | **Funciona** | Samsung `DH6DMB` 64 GB eMMC 5.1 (`0x0c0c4000`, SPI 110); `sweetemmc_mode=2` ADMA2 a `38 238 KiB/s`, raíz HFSX en `userdata` (`rd=emmcroot0`, partición de `46,93 GiB`) |
| Pantalla (ABL splash / SW) | **Funciona** | Panel vertical BOE TD4310 `1080×2160`, stride `4320`, `a8r8g8b8`, splash continuo en `0x9d400000` (`lavgpu=0 sweetfb_mdp=0` en Fase 3) |
| UI de iOS 16.7.16 | **Funciona** | Completó `DataMigration` inicial y alcanzó el lock screen `1080×2160` de `SpringBoard` (`SWEET FB: swap 10..17`) |
| Red USB | **Funciona** | DWC3 (`0x0a800000`) + QUSB2 PHY (`0x0c012000`), CDC-NCM (`192.168.7.2`, ping 1–2 ms) y log en vivo por UDP 5140 (`sweetusb=3`, estable más allá de 180 s en `sweetusbhold=1`) |
| Code signing de bring-up | **Funciona** | `cs_enforcement_disable=1`, `unentitled_ios_sim_launch=1`, `launchd_unsecure_cache=1`, stubs integrados AMFI/AKS |

---

## Qué falta (Próximas fases)

| Área | Estado | Notas |
| --- | --- | --- |
| Touch (Fase 4) | **Pendiente** | Synaptics DSX (`synaptics,dsx-i2c`) en `0x4b` sobre BLSP1 **QUP4** (`0x0c178000`, SPI 98), IRQ GPIO 67, reset GPIO 66 (reset incell del panel GPIO 53), `1080×2160` (`x-flip`/`y-flip`). Actualmente con `sweetouchi2c=0` |
| Botones físicos (Fase 4) | **Pendiente** | En `osborn`: Power = PM660 PON `kpdpwr`, **Vol+ = PM660 PON `resin`**, **Vol− = TLMM GPIO 42** (activo bajo), Smart Key = TLMM GPIO 44. Actualmente con `sweetkeys=0` |
| GPU Adreno 512 y MDP5 60 Hz (Fase 5) | **Pendiente** | `a512_zap.*` y `a530_{pfp,pm4}.fw` extraídos localmente; falta habilitar `LavenderGPU` y el scanout MDP5 a 60 Hz en `osborn` |
| Wi-Fi WCN3990 (Fase 6) | **Pendiente** | `wlanmdsp.mbn`, `bdwlan.*` y `Data.msc` extraídos localmente; pendiente tras las Fases 4–5 |
| Audio / Bluetooth / Cámara | **Falta** | Usa `max98927@3a` en QUP2 (`0x0c176000`, reset GPIO 43) + codec analógico PM660L (`0xf000`); BT y cámara sin implementar |

---

## Hitos en `osborn`

- **Fase 3 — eMMC ADMA2 + raíz HFSX y lock screen de `SpringBoard`.** Imagen HFSX `22208 MiB` de iOS 16.7.16 (`20H392`, CI Run `49598437042`) grabada en `userdata` (`mmcblk0p49`) y arrancada con `osborn-phase3-sw-mode2-signed.img` (`sweetemmc_mode=2`, `lavgpu=0`, `sweetfb_mdp=0`): completó `DataMigration`, sostuvo lecturas ADMA2 de `38 238 KiB/s` y dibujó el lock screen `1080×2160` de `SpringBoard` (`swap 10..17`).
- **Fase 2 — XNU 8796 + USB CDC-NCM.** Arranque solo lectura (`osborn-phase2-xnu-signed.img`, `sweetusbhold=1 sweetusb=3 cpus=4`) con `[0xB0000000, 0x100000000)` (`1,25 GiB`), enumeración CDC-NCM (`192.168.7.2`, ping 1–2 ms) y log por UDP 5140 estable más allá de 180 s (`rx 484 tx 54`).
- **Fase 1 — Shim bare-metal y pantalla.** Soporte `BOARD_OSBORN` (`1080×2160`, guarda `[0x80000000, ...)`, `resources/osborn_dtb.bin`, `tools/sign_avb1.py`): despertó el núcleo Gold `0x100` (`TGran16=1`), inicializó GICv3 (`0x17B80000`) y mostró el logo de Apple centrado en `0x9d400000`.
- **Fase 0 — Captura de hardware.** Volcado de `/sys/firmware/fdt`, GPT, `dmesg`, blobs de firmware y respaldos de particiones en `local-dump/`, documentados en [`docs/HARDWARE-OSBORN.md`](docs/HARDWARE-OSBORN.md).

---

## Cómo arranca y cómo compilar

```
ABL UEFI de Smartisan (firma AVB 1.0 BootSignature)
  -> partición recovery: shim osborn firmado con AVB 1.0 (Power + Volumen ABAJO)
  -> XNU 8796 + osborn ADT (PHYS_BASE=0xB0000000, 1,25 GiB) + boot args
  -> raíz HFSX en userdata (mmcblk0p49, rd=emmcroot0)
  -> launchd -> DataMigration -> backboardd -> SpringBoard (1080x2160)
```

1. **Kernel**: Compilado por [`.github/workflows/xnu.yml`](.github/workflows/xnu.yml) en `macos-15-intel`.
2. **Shim**: `BOARD=osborn ROOTDEV=emmcroot0 NO_DUMMY_RAMDISK=1 EXTRA_CMDLINE="..." shim/build.sh <kernel>` (usa `resources/osborn_dtb.bin` y `tools/mkadt.py --board osborn`).
3. **Firma AVB 1.0**: `python3 tools/sign_avb1.py -i shim/out/shim-boot.img -o osborn-signed.img --target /recovery`.
4. **Flash**: Grabar `ios16-root.simg` en `userdata` y `osborn-signed.img` en `recovery`; encender con **Power + Volumen ABAJO** (Nota: **Power + Volumen ARRIBA** entra en Fastboot).

Más detalles en [`docs/HARDWARE-OSBORN.md`](docs/HARDWARE-OSBORN.md), [`docs/BUILD.md`](docs/BUILD.md), [`docs/BOOT.md`](docs/BOOT.md) y [`docs/LEGAL.md`](docs/LEGAL.md).
