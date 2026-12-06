#!/usr/bin/env python3
"""Copy the complete, still untouched boot partition to the backup folder and verify it."""
import hashlib, importlib.util, socket, sys, time, pathlib
spec = importlib.util.spec_from_file_location("f", pathlib.Path(__file__).with_name("flash-over-usb.py"))
src = spec.loader.get_source("f")
shell_code = src[src.index("class Shell:"):src.index("sh = Shell()")]
PHONE = "172.16.42.1"
exec(shell_code)
out = pathlib.Path(r"D:\Nokia5-backup-20261204\boot-full.img")
assert not out.exists(), "full boot backup already exists"
sh = Shell()
dev = "/dev/disk/by-partlabel/boot"
sh.run(f"(dd if={dev} bs=1M 2>/dev/null | nc -l -p 4445) >/dev/null 2>&1 & true")
time.sleep(1.5)
data = bytearray()
with socket.create_connection((PHONE, 4445), timeout=30) as c:
    c.settimeout(10)
    try:
        while len(data) < 67108864:
            chunk = c.recv(1 << 20)
            if not chunk: break
            data += chunk
    except socket.timeout:
        pass
out.write_bytes(data)
h = hashlib.sha256(data).hexdigest()
ok = len(data) == 67108864 and h in sh.run(f"sha256sum {dev}")
print(len(data), h, "verify:", "OK" if ok else "MISMATCH", "| starts with", bytes(data[:8]))
sys.exit(0 if ok else 1)
