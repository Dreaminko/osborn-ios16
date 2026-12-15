# Notice and third-party credits

This repository adapts the `lavender-ios16` SDM660 XNU 8796 + iOS 16.7.16 port to the **Smartisan Nut Pro 2 (`osborn` / `OS105`)**, adding `osborn` board support (`shim/board.h`, `shim/loader.c`, `tools/mkadt.py`, `tools/check_payload.py`, `resources/osborn_dtb.bin`, `tools/sign_avb1.py`, `docs/HARDWARE-OSBORN.md`) on top of the `lavender` XNU patch series, shim, and tooling. It does not contain Apple binaries or Apple's XNU source, which is fetched from Apple's open-source release at build time.

## Base projects

- **lavender-ios16** — Upstream Redmi Note 7 (`lavender`) SDM660 XNU 8796 + iOS 16.7.16 bring-up tree (`0001`–`0760`), shim, drivers, and host tests.
- **ios-sweet** — [`dipa-studio/ios-sweet`](https://github.com/dipa-studio/ios-sweet), MIT License, Copyright (c) 2026 dipa-studio. Upstream tooling and methodology.
- **ios-lavender** — [`aLpHa-Git-69/ios-lavender`](https://github.com/aLpHa-Git-69/ios-lavender), branch `lavender` (base `0001`–`0192`, `shim/`, `tools/`, `tests/`). Upstream ships no LICENSE file; this code remains with its authors.
- **bergamota** — [`ry-diffusion/bergamota`](https://github.com/ry-diffusion/bergamota), `mkiosroot-macos.sh`, `img2simg.py`, and shim ideas.
- **ios-topaz** — [`MakrSas/ios-topaz`](https://github.com/MakrSas/ios-topaz), reference for the A73/A53 topology, Wi-Fi, and GPU work.
- **HakiOS** — [`oosexgang/hakios-xnu-kernel`](https://github.com/oosexgang/hakios-xnu-kernel), methodology reference.

## Apple

- **XNU** — Apple open-source `xnu-8796`, Apple Public Source License (APSL).
- The iOS userland, IPSW, device trees, dyld shared cache, and other Apple binaries are **not** included and are not licensed by this repository.

## Tools

- **TWRP** — recovery image used for backups, `osborn` FDT/GPT capture, and log pulls.
- **LLVM/clang/LLD** — kernel and shim toolchain.
- **Docker** — reproducible shim build.

## Historical `docs/images/`

`docs/images/lock-screen.jpg`, `settings.jpg`, `siri-setup.jpg`, `boot-self-tests.jpg`, and `home-screen.png` are historical milestone images from the upstream Redmi Note 7 (`lavender`) bring-up, preserved for reference.

## Original work

The original documentation (`docs/HARDWARE-OSBORN.md`, updated `osborn` docs), `tools/sign_avb1.py`, `osborn` board adaptations, `tests/host/`, `tools/fdtdump.py`, `tools/build-shim.sh`, `tools/pull-sweetlog.sh`, and `fix-datamigration.sh` are MIT (see `LICENSE`).
