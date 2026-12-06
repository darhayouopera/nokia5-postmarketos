#!/usr/bin/env python3
"""Run commands in the postmarketOS initramfs debug shell (telnet over the USB cable only)."""
import socket, sys, time, re

def clean(sock, data):
    out, i = bytearray(), 0
    while i < len(data):
        if data[i] == 255 and i + 2 < len(data):          # telnet negotiation: refuse everything
            verb, opt = data[i + 1], data[i + 2]
            if verb == 253: sock.sendall(bytes([255, 252, opt]))
            elif verb == 251: sock.sendall(bytes([255, 254, opt]))
            i += 3
        else:
            out.append(data[i]); i += 1
    return bytes(out)

def read_until(sock, marker, timeout):
    buf, end = b"", time.time() + timeout
    while time.time() < end:
        try:
            chunk = sock.recv(65536)
            if not chunk: break
            buf += clean(sock, chunk)
            if marker and marker in buf: break
        except socket.timeout:
            pass
    return buf

s = socket.create_connection(("172.16.42.1", 23), timeout=5); s.settimeout(0.5)
read_until(s, None, 2)
s.sendall(b"stty -echo\r\n"); read_until(s, None, 1)
for cmd in sys.argv[1:]:
    s.sendall((cmd + "; echo __E''ND__\r\n").encode())
    text = read_until(s, b"__END__", 25).decode(errors="replace")
    print(f"$ {cmd}\n{re.sub(chr(27) + r'\[[0-9;]*[A-Za-z]', '', text).replace('__END__', '').strip()}\n")
s.close()
