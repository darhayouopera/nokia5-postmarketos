#!/usr/bin/env python3
"""Pull every flattened device tree out of the stock Nokia 5 recovery image and decompile it."""
import gzip, io, struct, subprocess, sys, zlib, pathlib

src = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
data = src.read_bytes()
magic, ksize, kaddr, rsize, raddr, ssize, saddr, taddr, page, hver = struct.unpack_from("<8s9I", data, 0)
print("magic", magic, "kernel", ksize, "ramdisk", rsize, "second", ssize, "page", page, "hdr/dt", hver)
print("cmdline:", data[64:576].split(b"\0")[0].decode(errors="replace"))
print("addresses: kernel %#x ramdisk %#x tags %#x" % (kaddr, raddr, taddr))

blobs, seen, pos = [], set(), 0
while True:
    pos = data.find(b"\xd0\x0d\xfe\xed", pos)
    if pos < 0: break
    size = struct.unpack_from(">I", data, pos + 4)[0]
    if 1024 < size < 2_000_000 and pos + size <= len(data):
        b = data[pos:pos + size]
        if b not in seen:
            seen.add(b); blobs.append((pos, b))
    pos += 4
print("device trees found:", len(blobs))
for i, (off, b) in enumerate(blobs):
    f = out / f"stock-{i:02d}.dtb"; f.write_bytes(b)
    subprocess.run(["dtc", "-q", "-I", "dtb", "-O", "dts", "-o", str(f.with_suffix(".dts")), str(f)])
    q = lambda p, t="x": subprocess.run(["fdtget", "-t", t, str(f), "/", p], capture_output=True, text=True).stdout.strip()
    print(i, hex(off), "| model:", q("model", "s"), "| msm-id:", q("qcom,msm-id"), "| board-id:", q("qcom,board-id"))
