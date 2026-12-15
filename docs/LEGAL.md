# Legal and safety

## Research project

This is a non-commercial research project. It is not affiliated with Apple, Smartisan, Xiaomi, or Qualcomm.
It is not a product, not a daily driver, and not a supported way to run iOS on non-Apple hardware.

## Apple software

- **XNU** is open source under the Apple Public Source License (APSL). The XNU source used here is
  `xnu-8796` from Apple's open-source distributions.
- The **iOS userland**, the **IPSW**, the **device trees**, the **dyld shared cache**, and the other
  Apple binaries are **not** distributed in this repository. You must obtain them yourself and
  comply with Apple's license terms.
- Downloading and using Apple firmware may be subject to Apple's EULA and to local law. In some
  jurisdictions, circumventing technical protection measures is restricted. You are responsible for
  how you use this information.
- Do not redistribute Apple binaries, extracted userland, the IPSW, or the root image from this
  project.

## Device safety

- Flashing `userdata` erases Android and any data on it. Back up `boot`, `recovery`, `abl`, `vbmeta`,
  `persist`, `modemst1/2`, `fsg`, and the GPT first.
- A buggy storage driver can corrupt the GPT. Boot read-only (`sweetusbhold=1 emmcrw=0`) before enabling writes.
- Do not touch `xbl`, `abl`, `fsg`, `modemst1/2`, or `persist`.
- The port has permissive AMFI/sandbox, an AppleKeyStore stub, and no data protection. Do not use
  personal data, an Apple ID, iCloud, or any account on this device.

## Privacy

This repository does not include device IMEI, Apple IDs, personal paths, or user data. Boot logs should be sanitized before publication (redact eMMC CID/serial, preboot UUID, and any personal information).

## License

The original documentation and scripts in this repository are MIT (see `LICENSE`). The base trees
and patches retain their own licenses and attribution; see `NOTICE.md`. Apple's XNU remains under
the APSL. Nothing in this repository grants a license to Apple's proprietary userland or firmware.
