#!/bin/sh
# root: install what the PIN row in Settings needs, and check the helper with a throw-away PIN (never over a real one)
set -e
cd "$(dirname "$0")"
install -m 644 pinstore.py /usr/lib/nd1-pin/
install -m 755 nd1-pin-set /usr/libexec/
install -m 644 ru.nd1.pin.policy /usr/share/polkit-1/actions/
if [ -e /var/lib/nd1-finger/pin ]; then
  echo "a PIN is already set: not testing over it"; : > /var/lib/nd1-pin.set; chmod 644 /var/lib/nd1-pin.set
else
  echo 1234567 | /usr/libexec/nd1-pin-set set && nd1-pin status
  echo abc | /usr/libexec/nd1-pin-set set || echo "text rejected ($?)"
  /usr/libexec/nd1-pin-set remove && nd1-pin status; ls /var/lib/nd1-pin.set 2>/dev/null || echo "mark removed"
fi
pkaction --action-id ru.nd1.pin.set | head -1
