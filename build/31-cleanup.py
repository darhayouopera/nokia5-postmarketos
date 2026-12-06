#!/usr/bin/env python3
"""Drop the bit-banged amp bus (gpio22/23 are reserved by the secure world)."""
import re
p = '/mnt/c/Users/Darhanelo/Desktop/Nokia5/build/make-nd1-dts.py'
t = open(p).read()
t2 = re.sub(r'/\* the stock system drives the TFA9891.*?\n&\{/\} \{\n\ti2c-amp \{.*?\n\t\};\n\};\n\n', '', t, flags=re.S)
t2 = t2.replace('Not yet: speaker amplifier, modem.', 'Not yet: loudspeaker (TFA9891 amp), modem, fingerprint.')
open(p, 'w').write(t2)
print('removed' if 'i2c-amp' not in t2 else 'STILL PRESENT')
