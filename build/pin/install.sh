#!/bin/sh
# root. install.sh test    - files plus a throw-away PAM service, verified with a random PIN; the lock screen is untouched
#       install.sh enable  - put the service file in place for the lock screen
set -e
cd "$(dirname "$0")"
if [ "$1" = enable ]; then
  install -m 644 phosh.pam /etc/pam.d/phosh; echo "enabled"
else
  install -d -m 755 /usr/lib/nd1-pin
  install -m 644 pinstore.py /usr/lib/nd1-pin/
  install -m 755 nd1-pin /usr/sbin/
  install -m 755 nd1-pin-check nd1-pin-server /usr/libexec/
  install -m 644 nd1-pin.socket 'nd1-pin@.service' /usr/lib/systemd/system/
  systemctl daemon-reload
  systemctl enable --now nd1-pin.socket 2>&1 | tail -1
  [ ! -e /var/lib/nd1-finger/pin ] || { echo "a PIN already exists, not testing over it"; exit 1; }
  install -m 644 phosh.pam /etc/pam.d/nd1-pintest
fi
S=/etc/pam.d/phosh; [ "$1" = enable ] && N=phosh || N=nd1-pintest
python3 - "$N" <<'PY'
import secrets, subprocess, sys
sys.path.insert(0, '/usr/lib/nd1-pin'); sys.dont_write_bytecode = True
import pinstore
name = sys.argv[1]
assert not __import__('os').path.exists(pinstore.HASH), 'a PIN already exists'
pin = '%06d' % secrets.randbelow(10**6); bad = '%06d' % ((int(pin) + 1) % 10**6)
def run(secret):
    out = subprocess.run(['runuser', '-u', 'user', '--', 'python3', '-I', '/tmp/pamtest.py', name], input=secret + '\n', capture_output=True, text=True, timeout=30).stdout.strip()
    return '%s failures=%d' % (out, pinstore.failures())
try:
    pinstore.save(pin)
    print('right PIN        ', run(pin))
    print('wrong PIN        ', run(bad))
    print('right PIN again  ', run(pin))
    print('not a PIN (text) ', run('definitely-not-it'))
    for i in range(5): last = run(bad)
    print('5 wrong PINs     ', last)
    print('right PIN locked ', run(pin))
finally:
    pinstore.remove()
print('test PIN removed')
PY
[ "$1" = enable ] || rm -f /etc/pam.d/nd1-pintest
