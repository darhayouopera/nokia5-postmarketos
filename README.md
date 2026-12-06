# Nokia 5 (TA-1053, "nd1") — postmarketOS / Phosh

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

Scripts assume the author's setup (WSL distro `pmos`, phone at `172.16.42.1` over USB). Use at your own risk — flashing can brick the device.

License: GPL-2.0-only (see `LICENSE`).
