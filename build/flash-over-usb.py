#!/usr/bin/env python3
"""Write an image to a named partition of the phone through the initramfs shell, then read it back.

usage: flash-over-usb.py <partition-label> <image>
"""
import hashlib, os, socket, sys, threading, time

PHONE, PORT = "172.16.42.1", 4444
label, image = sys.argv[1], sys.argv[2]
assert label in ("boot", "userdata"), "refusing to touch any other partition"
size = os.path.getsize(image)
digest = hashlib.sha256()
with open(image, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        digest.update(chunk)
want = digest.hexdigest()

class Shell:
    def __init__(self):
        self.s = socket.create_connection((PHONE, 23), timeout=5); self.s.settimeout(0.5)
        self._read(None, 2); self.s.sendall(b"stty -echo\r\n"); self._read(None, 1)
    def _read(self, marker, timeout):
        buf, end = b"", time.time() + timeout
        while time.time() < end:
            try:
                chunk = self.s.recv(65536)
            except socket.timeout:
                continue
            if not chunk: break
            i = 0
            while i < len(chunk):
                if chunk[i] == 255 and i + 2 < len(chunk):
                    if chunk[i+1] == 253: self.s.sendall(bytes([255, 252, chunk[i+2]]))
                    elif chunk[i+1] == 251: self.s.sendall(bytes([255, 254, chunk[i+2]]))
                    i += 3
                else:
                    buf += chunk[i:i+1]; i += 1
            if marker and marker in buf: break
        return buf.decode(errors="replace")
    def run(self, cmd, timeout=600):
        self.s.sendall((cmd + "; echo __E''ND__\r\n").encode())
        out = self._read(b"__END__", timeout)
        assert "__END__" in out, "no answer from phone: " + out[-300:]
        return out.split("__END__")[0]

sh = Shell()
dev = f"/dev/disk/by-partlabel/{label}"
cap = int([w for w in sh.run(f"blockdev --getsize64 {dev}").split() if w.isdigit()][-1])
assert size <= cap, f"image {size} larger than partition {cap}"
sh.run("rm -f /tmp/dd.done /tmp/dd.log")
# head -c ends the stream at the exact size: the phone's nc does not exit on its own
sh.run(f"(nc -l -p {PORT} | {{ head -c {size} | dd of={dev} bs=1M iflag=fullblock conv=fsync 2>/tmp/dd.log; touch /tmp/dd.done; }}) >/dev/null 2>&1 & true")
time.sleep(1.5)
t, sent = time.time(), 0
with socket.create_connection((PHONE, PORT), timeout=60) as c, open(image, "rb") as f:
    c.settimeout(300)
    for chunk in iter(lambda: f.read(1 << 20), b""):
        c.sendall(chunk); sent += len(chunk)
    c.shutdown(socket.SHUT_WR)
    time.sleep(2)
print(f"sent {sent} bytes in {time.time()-t:.0f}s")
print(sh.run("i=0; while [ ! -f /tmp/dd.done ] && [ $i -lt 300 ]; do sleep 1; i=$((i+1)); done; cat /tmp/dd.log; sync; echo 3 > /proc/sys/vm/drop_caches"))
back = sh.run(f"head -c {size} {dev} | sha256sum")
ok = want in back
print("verify:", "OK" if ok else "MISMATCH\n" + back)
sys.exit(0 if ok else 1)
