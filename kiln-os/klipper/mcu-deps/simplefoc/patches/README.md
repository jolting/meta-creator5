<!-- SPDX-License-Identifier: MIT -->
# Kiln's patches to SimpleFOC: MIT, as SimpleFOC

Everything in this folder is under the **MIT License**, the same license as
SimpleFOC ([Arduino-FOC](https://github.com/simplefoc/Arduino-FOC) and
[Arduino-FOC-drivers](https://github.com/simplefoc/Arduino-FOC-drivers)), so
the patches can go upstream as they are. The license text is [LICENSE](https://github.com/kilnos-labs/meta-creator5/blob/main/kiln-os/klipper/mcu-deps/simplefoc/patches/LICENSE).
This folder is the one exception to Kiln OS's GPL-3.0-or-later: nothing else
in the repository is MIT, and no GPL code is in these patches.

- One folder per SimpleFOC repository, `git am` format, numbered in writing
  order. Each message carries `SPDX-License-Identifier: MIT`.
- The patched files keep SimpleFOC's own license and notices.
- SimpleFOC itself is fetched at the commits in `../simplefoc.pins` and never
  copied into this repository.
- Details: [docs/creator5/simplefoc.md](https://github.com/kilnos-labs/meta-creator5/blob/main/docs/creator5/simplefoc.md).
