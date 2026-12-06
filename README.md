# Nokia 5 (TA-1053, "nd1") — postmarketOS / Phosh

**English** · [Русский](README.ru.md)

Scripts, kernel modules' sources, device-tree overlays and packaging files used to bring up
postmarketOS (mainline kernel 7.1, msm8937) with Phosh on the Nokia 5.

Working: touch, display panel, Wi-Fi, audio, ◁ ○ ▢ buttons and fingerprint reader (Goodix, via a userspace daemon),
lock-screen PIN, both cameras (S5K4H8 front, IMX258 rear) with Megapixels.

Not working / open: front camera after suspend is flaky, no autofocus/flash, Megapixels may freeze after the first shot.

## Layout
- `build/` — numbered stage scripts (`01-…` onward), kernel module sources, DTS files, `finger/` (fingerprint daemon),
  `camera/`, `pin/`, `phosh/` and `gcc/` (patched Phosh / gnome-control-center), `pkg/` (APKBUILD of `nokia-nd1-support`).
- Root `*.ps1` — Windows helpers (USB drivers, Wi-Fi, fastboot).

## Not included
Stock firmware, Goodix firmware/config blobs, phone images and backups, built `.ko` files. Extract the proprietary
blobs from your own device; do not redistribute them.

## Getting the Goodix firmware from your own phone

The Goodix sensor (which also provides the ◁ and ▢ keys) needs firmware that stock Android loads from the TrustZone app `goodixfp`.

1. Get the stock `system` partition: image `system`/`modem`/`persist` from stock Android before installing Linux, or use a stock image of the same version (author: `TA-1024_00WW`).
2. Copy `/system/etc/firmware/goodixfp.mdt` and `goodixfp.b00 … bNN` into `/root/gx/fw/` (see `build/st13.sh`).
3. `python3 build/ta1.py` — assembles `/root/gx/goodixfp.elf` from the pieces.
4. `python3 build/fwtab.py` — dumps every table entry as `fwN.bin` + `cfgN.bin`. Table addresses are specific to `TA-1024_00WW`; other builds need them found again.
5. Pick the entry matching your sensor cover. Author's glass cover → entry **10** (`GF5216_TC2_OTP3_HV_04.11.24`, glass175); entry 23 gave no ◁/▢ events.
6. Put `fw10.bin` and `cfg10.bin` in `build/goodix/`; `build/keys/install.sh` installs them to `/usr/lib/nokia-nd1-keys/`.

Never commit these files; `.gitignore` excludes `*.bin`.

Scripts assume the author's setup (WSL distro `pmos`, phone at `172.16.42.1` over USB). Use at your own risk — flashing can brick the device.

License: GPL-2.0-only (see `LICENSE`).
