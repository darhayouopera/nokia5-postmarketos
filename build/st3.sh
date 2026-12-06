#!/bin/sh
# Convert the stock Android kernel (from the phone backup) into an ELF with symbols,
# to read how the stock touch driver NVTtouch_206 handles the capacitive keys.
# Run by hand in WSL "pmos". Installs vmlinux-to-elf (github.com/marin-m) into a venv.
set -e
cd /root/stockk
python3 -c "import ensurepip" 2>/dev/null || { apt-get update -qq; apt-get install -y -qq python3-venv >/dev/null; }
[ -x venv/bin/pip ] || { rm -rf /root/stockk/venv; python3 -m venv venv; }
[ -f "$(python3 -c "import sysconfig;print(sysconfig.get_paths()['include'])")/Python.h" ] || { apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-dev build-essential >/dev/null; }
./venv/bin/pip install -q git+https://github.com/marin-m/vmlinux-to-elf
[ -f vmlinux.elf ] || ./venv/bin/vmlinux-to-elf Image-boot-full vmlinux.elf
ls -l vmlinux.elf
which aarch64-linux-gnu-objdump llvm-objdump objdump || echo "no objdump found"
echo ST3-OK
