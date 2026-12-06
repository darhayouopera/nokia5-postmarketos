"""Root-only storage of the lock screen PIN (scrypt hash) with a limit on wrong attempts."""
import fcntl, hashlib, hmac, os
DIR = '/var/lib/nd1-finger'
HASH, FAILS = DIR + '/pin', DIR + '/pinfails'      # the sensor service deletes FAILS after any successful unlock
MARK = '/var/lib/nd1-pin.set'                       # tells Settings (unprivileged) that a PIN exists
MIN, MAX, LIMIT = 4, 12, 5

def looks_like_pin(s):
    return MIN <= len(s) <= MAX and s.isascii() and s.isdigit()

def _hash(pin, salt):
    return hashlib.scrypt(pin.encode(), salt=salt, n=2**14, r=8, p=1, dklen=32)

def _write(path, data):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'wb') as f:
        f.write(data)

def failures():
    try:
        return int(open(FAILS).read() or 0)
    except (OSError, ValueError):
        return 0

def save(pin):
    os.makedirs(DIR, mode=0o700, exist_ok=True)
    salt = os.urandom(16)
    _write(HASH, salt + _hash(pin, salt))
    _write(MARK, b'')
    os.chmod(MARK, 0o644)
    _reset()

def _reset():
    if os.path.exists(FAILS):
        os.remove(FAILS)

def remove():
    for path in (HASH, MARK):
        if os.path.exists(path):
            os.remove(path)
    _reset()

def check(secret):
    """True only for the right PIN. Anything that is not shaped like a PIN (a password) is not counted."""
    if not looks_like_pin(secret) or not os.path.exists(HASH):
        return False
    with open(HASH, 'rb') as f:
        fcntl.flock(f, fcntl.LOCK_EX)              # one attempt at a time
        n = failures()
        if n >= LIMIT:
            return False
        _write(FAILS, b'%d' % (n + 1))             # counted before the answer is known
        data = f.read()
        if hmac.compare_digest(_hash(secret, data[:16]), data[16:]):
            _reset()
            return True
    return False
