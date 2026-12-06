#!/bin/sh
# root: check the new greetd login settings under a test name with a throw-away PIN (the real one is
# set aside and restored), then put them in place.
set -e
cd "$(dirname "$0")"
echo "-- current system file"; grep -vE "^\s*(#|$)" /usr/lib/pam.d/greetd
install -m 644 greetd.pam /etc/pam.d/nd1-greettest
H=/var/lib/nd1-finger/pin; B=$H.keep
[ ! -e $B ] || { echo "a kept PIN is left over, stopping"; exit 1; }
cp -p $H $B
restore() { mv -f $B $H; rm -f /var/lib/nd1-finger/pinfails /etc/pam.d/nd1-greettest /var/lib/nd1-finger/pin.test; }
trap restore EXIT
sum=$(sha256sum < $B)
python3 -B - <<'PY'
import secrets, subprocess, sys
sys.path.insert(0, '/usr/lib/nd1-pin'); import pinstore
pin = '%06d' % secrets.randbelow(10**6); bad = '%06d' % ((int(pin) + 1) % 10**6)
pinstore.save(pin)
for label, s in (('right PIN', pin), ('wrong PIN', bad), ('not a PIN', 'definitely-not-it')):
    r = subprocess.run(['python3', '-I', '/tmp/pamtest.py', 'nd1-greettest'], input=s + '\n', capture_output=True, text=True, timeout=30)
    print('%-10s %s' % (label, r.stdout.strip()))
    if label == 'right PIN' and 'auth=OK' not in r.stdout:
        sys.exit('the right PIN was not accepted: nothing enabled')
PY
restore; trap - EXIT
[ "$(sha256sum < $H)" = "$sum" ] && echo "your PIN restored unchanged"
install -m 644 greetd.pam /etc/pam.d/greetd
echo "enabled for the login screen"; nd1-pin status
