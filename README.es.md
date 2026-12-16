# iOS 16 en el Smartisan Nut Pro 2 (`osborn` / 坚果 Pro 2)

Port de investigación, no comercial, de **XNU 8796** (Darwin 22 / iOS 16) y del userland de **iPhone X (D22AP) iOS 16.7.16 (`20H392`)** al **Smartisan Nut Pro 2** (`osborn` / `OS105`, Qualcomm SDM660 / Snapdragon 660), construido sobre la base SDM660 de `lavender-ios16`.

> **Estado (Fase 5B de `osborn` completada; Fase 5C en curso):** Arranca desde un shim autofirmado con **AVB 1.0** en `recovery`, entra en **XNU 8796** usando la ventana de RAM contigua `[0xB0000000, 0x100000000)` (1,25 GiB) y alcanza el **lock screen, pantalla de inicio, Centro de control y Ajustes de iOS 16.7.16 (`1080×2160`)** con **4 núcleos Cortex-A73 Gold**, **scanout MDP5 a 60 Hz con doble búfer por hardware**, **GPU Adreno 512 y servicio `LavenderGPU`** (con firmware `a512_zap` firmado por Smartisan), **táctil `synaptics_dsx@4b` en QUP4**, **botones físicos remapeados**, **eMMC ADMA2** (`~38 MB/s`) y **red USB CDC-NCM** (`192.168.7.2`). Mesa Freedreno `FD512` `sweetgl.dylib` ([`tools/sweetgl/`](tools/sweetgl/), [`.github/workflows/sweetgl.yml`](.github/workflows/sweetgl.yml)) ya está integrado y compilado en CI (Run `49717406022`) para la Fase 5C en el dispositivo; después sigue la Fase 6 (Wi-Fi WCN3990). Es un bring-up experimental, no un teléfono de uso diario. En este repositorio no se distribuyen binarios de Apple.

---

## Qué funciona en `osborn`

| Área | Estado | Notas |
| --- | --- | --- |
| Shim y firma AVB 1.0 | **Funciona** | Shim `BOARD=osborn` (`resources/osborn_dtb.bin`, `qcom,board-id=<0x1000b 0x0>`) autofirmado con `tools/sign_avb1.py` (`BootSignature` DER ASN.1) desde `recovery` (**Power + Volumen ABAJO**) |
| Arranque XNU | **Funciona** | `xnu-8796` (`kernel.development.lavender`), Mach-O arm64, `PHYS_BASE=0xB0000000` / `MEM_SIZE=0x50000000` (1,25 GiB contiguos por debajo de 4 GiB, evitando `ramoops_mem@ac000000`) |
| CPU | **Funciona** | 4× Cortex-A73 Gold (`0x100..0x103`, páginas de 16 KiB, `TGran16=1`, `cpus=4`); los 4× Cortex-A53 Silver (`0x0..0x3`, `TGran16=0`) quedan aparcados vía PSCI |
| GICv3 / timers | **Funciona** | GIC `0x17a00000` / `0x17b00000` (`GICD=0x12`, `GICR=0x17B80000`) y timer de 19,2 MHz (`0x17920000`) |
| eMMC (SDCC v5) | **Funciona** | Samsung `DH6DMB` 64 GB eMMC 5.1 (`0x0c0c4000`, SPI 110); `sweetemmc_mode=2` ADMA2 a `38 238 KiB/s`, raíz HFSX en `userdata` (`rd=emmcroot0`, partición de `46,93 GiB`) |
| Pantalla / MDP5 60 Hz | **Funciona** | Panel vertical BOE TD4310 `1080×2160`, stride `4320`, `0x9d400000`; scanout MDP5 a 60 Hz con doble búfer por hardware verificado en Fase 5A (`sweetfb_hz=60`) |
| GPU Adreno 512 (`LavenderGPU`) | **Hardware y servicio funcionan** | Fase 5B: firmware nativo `a512_zap.{mdt,b02}` de Smartisan autenticado por TZ (`ret 0 res 0`), `TRUST 00000000`, `64-bit+UCHE ready` y servicio IOKit `LavenderGPU` activo (`lavgpu=30`); falta `/usr/lib/sweetgl.dylib` (Fase 5C) |
| UI de iOS 16.7.16 | **Funciona** | Lock screen, pantalla de inicio, Centro de control y Ajustes a `1080×2160` |
| Touch (`synaptics_dsx@4b`) | **Funciona** | Parche `0800`: I2C bit-bang en QUP4 (TLMM NORTH GPIO 14/15, `0x4b`, `err=0`), multitouch 1:1 en `1080×2160` con `sweetouchflip=0` |
| Botones físicos | **Funciona** | Parche `0800`: Power (`KPDPWR`), Vol+ (PM660 PON `RESIN`), Vol− (TLMM SOUTH GPIO 42) y Smart Key/Home (TLMM SOUTH GPIO 44) verificados |
| Red USB | **Funciona** | DWC3 (`0x0a800000`) + QUSB2 PHY (`0x0c012000`), CDC-NCM (`192.168.7.2`, ping 1–2 ms) y log en vivo por UDP 5140 (`sweetusb=3`) |
| Code signing de bring-up | **Funciona** | `cs_enforcement_disable=1`, `unentitled_ios_sim_launch=1`, `launchd_unsecure_cache=1`, stubs integrados AMFI/AKS |

---

## Qué falta (Próximas fases)

| Área | Estado | Notas |
| --- | --- | --- |
| Userland GLES (`sweetgl.dylib`, Fase 5C) | **En curso** | [`tools/sweetgl/`](tools/sweetgl/) + [`.github/workflows/sweetgl.yml`](.github/workflows/sweetgl.yml) integrados (`e06d4c9`–`5b02b13`); `sweetgl.dylib` (Mesa `26.3.0-rc2` Freedreno `FD512`) compilado por CI Run `49717406022` y empaquetado localmente (`osborn-sweetgl-stage-v3.bin`), pendiente de verificación GLES en `backboardd` sin `lavinject=-` |
| Wi-Fi WCN3990 (Fase 6) | **Pendiente** | `wlanmdsp.mbn`, `bdwlan.*` y `Data.msc` extraídos localmente; pendiente tras la Fase 5 |
| Audio / Bluetooth / Cámara | **Falta** | Usa `max98927@3a` en QUP2 (`0x0c176000`, reset GPIO 43) + codec analógico PM660L (`0xf000`); BT y cámara sin implementar |

---

## Hitos en `osborn`

- **Fase 5C (En curso) — `sweetgl.dylib` (Mesa Freedreno `FD512`).** Añadidos [`tools/sweetgl/`](tools/sweetgl/) y [`.github/workflows/sweetgl.yml`](.github/workflows/sweetgl.yml) (`e06d4c9`–`5b02b13`); compilado en CI Run `49717406022` y preparado localmente para pruebas GLES en el dispositivo.
- **Fase 5B — Hardware Adreno 512 y servicio `LavenderGPU`.** Se reemplazó `a512_zap` de Xiaomi por el nativo de Smartisan (`a512_zap.{mdt,b02}`) vía `LAVUPD01` reversible (`osborn-gpu-zap.upd`), superando todas las comprobaciones (`auth_and_reset: ret 0 res 0`, `TRUST 00000000`, `64-bit+UCHE ready`, `LavenderGPU: service started`).
- **Fase 5A — Scanout MDP5 60 Hz.** Scanout por hardware a 60 Hz fluido sin tearing ni ghosting en Lock Screen, Home, Centro de control y Ajustes.
- **Fase 4 — Botones físicos y táctil `synaptics_dsx@4b` en QUP4.** Parche `xnu/patches/0800-osborn-keys-and-synaptics-touch.patch` (CI Run `49617287782`) y `sweetbattery=1` en `shim/build.sh`; botones y multitouch 1:1 `1080×2160` (`err=0`, `sweetouchflip=0`) verificados en el dispositivo.
- **Fase 3 — eMMC ADMA2 + raíz HFSX y lock screen de `SpringBoard`.** Imagen HFSX `22208 MiB` (CI Run `49598437042`) en `userdata`, lecturas ADMA2 a `38 238 KiB/s` y pantalla de bloqueo `1080×2160`.
- **Fases 0–2 — Captura de hardware, shim AVB 1.0 y XNU + USB CDC-NCM.** Ventana `[0xB0000000, 0x100000000)` (`1,25 GiB`), CDC-NCM `192.168.7.2` y log UDP 5140 estable.

---

## Cómo arranca y cómo compilar

```
ABL UEFI de Smartisan (firma AVB 1.0 BootSignature)
  -> partición recovery: shim osborn firmado con AVB 1.0 (Power + Volumen ABAJO)
  -> XNU 8796 + osborn ADT (PHYS_BASE=0xB0000000, 1,25 GiB) + boot args
  -> raíz HFSX en userdata (mmcblk0p49, rd=emmcroot0)
  -> launchd -> DataMigration -> backboardd -> SpringBoard (1080x2160, MDP5 60 Hz, touch y botones)
```

1. **Kernel**: Compilado por [`.github/workflows/xnu.yml`](.github/workflows/xnu.yml) en `macos-15-intel`.
2. **Shim**: `BOARD=osborn ROOTDEV=emmcroot0 NO_DUMMY_RAMDISK=1 EXTRA_CMDLINE="..." shim/build.sh <kernel>` (usa `resources/osborn_dtb.bin` y `tools/mkadt.py --board osborn`).
3. **Firma AVB 1.0**: `python3 tools/sign_avb1.py -i shim/out/shim-boot.img -o osborn-signed.img --target /recovery`.
4. **Flash**: Grabar `ios16-root.simg` en `userdata` y `osborn-signed.img` en `recovery`; encender con **Power + Volumen ABAJO** (Nota: **Power + Volumen ARRIBA** entra en Fastboot).

Más detalles en [`docs/HARDWARE-OSBORN.md`](docs/HARDWARE-OSBORN.md), [`docs/BUILD.md`](docs/BUILD.md), [`docs/BOOT.md`](docs/BOOT.md) y [`docs/LEGAL.md`](docs/LEGAL.md).
