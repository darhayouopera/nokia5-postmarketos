#!/usr/bin/env python3
"""Run as the phone user, like the lock screen: authenticate against a PAM service with the secret on stdin.
Prints the result and how often PAM asked for the secret."""
import ctypes as C, sys
service, secret = sys.argv[1], sys.stdin.readline().rstrip('\n')
pam, libc = C.CDLL('libpam.so.0'), C.CDLL(None)
libc.calloc.restype = C.c_void_p; libc.strdup.restype = C.c_void_p; libc.strdup.argtypes = [C.c_char_p]
class Msg(C.Structure): _fields_ = [('style', C.c_int), ('msg', C.c_char_p)]
class Resp(C.Structure): _fields_ = [('resp', C.c_void_p), ('code', C.c_int)]
CONV = C.CFUNCTYPE(C.c_int, C.c_int, C.POINTER(C.POINTER(Msg)), C.POINTER(C.c_void_p), C.c_void_p)
asked = []
def conv(n, msgs, out, data):
    arr = C.cast(libc.calloc(n, C.sizeof(Resp)), C.POINTER(Resp))
    for i in range(n):
        if msgs[i].contents.style in (1, 2):
            asked.append(1); arr[i].resp = libc.strdup(secret.encode())
    out[0] = C.cast(arr, C.c_void_p).value
    return 0
class Conv(C.Structure): _fields_ = [('conv', CONV), ('data', C.c_void_p)]
libc.calloc.argtypes = [C.c_size_t, C.c_size_t]
c, h = Conv(CONV(conv), None), C.c_void_p()
pam.pam_start(service.encode(), b'user', C.byref(c), C.byref(h))
r = pam.pam_authenticate(h, 0)
a = pam.pam_acct_mgmt(h, 0) if r == 0 else None
pam.pam_end(h, r)
print('auth=%s acct=%s asked=%d' % ('OK' if r == 0 else 'FAIL(%d)' % r, a, len(asked)))
