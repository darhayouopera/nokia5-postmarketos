#!/usr/bin/env python3
"""Keep what the service needs from the collected samples: the sensor's common pattern and a reference background."""
import os, sys
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matcher as M
D = np.load('/var/lib/nd1-finger/data.npz')
fd = os.open('/var/lib/nd1-finger/calib.npz', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, 'wb') as f:
    np.savez(f, common=M.common_pattern([M.prepare(D['base'], x) for x in D['other']]), base=D['base'])
print('calibration written')
