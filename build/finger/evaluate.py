#!/usr/bin/env python3
"""Choose preprocessing and threshold from the collected frames. Runs on the phone; prints numbers only.
own: leave one out against the other 19; others: against all 20 own frames."""
import sys, time
import numpy as np
D = np.load('/var/lib/nd1-finger/data.npz')
base, own, other = D['base'].astype(float), D['own'].astype(float), D['other'].astype(float)
used = np.flatnonzero(base.any(axis=0))

def box(a, r):
    if r == 0:
        return a
    p = np.pad(a, r, mode='edge'); c = np.pad(p.cumsum(0).cumsum(1), ((1, 0), (1, 0))); k = 2 * r + 1
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)

def unit(d):
    d = d - d.mean(); return d / (d.std() or 1.0)

def prep(f, lo, hi, ratio, rows, local):
    d = (base - f)[1:rows, used]
    if ratio:
        d = d / np.maximum(base[1:rows, used], 500)
    d = d - np.median(d, axis=0); d = d - np.median(d, axis=1)[:, None]
    d = box(d, lo) - box(d, hi)
    if local:                                   # even out contrast across the frame
        d = d / np.sqrt(np.maximum(box(d * d, 6), (0.25 * d.std()) ** 2 + 1e-12))
    return unit(np.clip(unit(d), -3, 3))

def rotate(a, deg):
    if not deg:
        return a
    h, w = a.shape; t = np.radians(deg); c, s = np.cos(t), np.sin(t)
    y, x = np.mgrid[0:h, 0:w].astype(float); y -= (h - 1) / 2; x -= (w - 1) / 2
    sy = np.clip(c * y - s * x + (h - 1) / 2, 0, h - 1.001); sx = np.clip(s * y + c * x + (w - 1) / 2, 0, w - 1.001)
    iy, ix = sy.astype(int), sx.astype(int); fy, fx = sy - iy, sx - ix
    return unit((a[iy, ix] * (1 - fy) * (1 - fx) + a[iy + 1, ix] * fy * (1 - fx) +
                 a[iy, ix + 1] * (1 - fy) * fx + a[iy + 1, ix + 1] * fy * fx))

def run(name, lo=1, hi=5, ratio=False, rows=60, local=False, common=False, angles=(0,), keep=(0.5, 3)):
    t0 = time.time()
    P = lambda f: prep(f, lo, hi, ratio, rows, local)
    O = [P(f) for f in own]; X = [P(f) for f in other]
    if common:                                   # what every finger shares, learnt from the first 10 other frames only
        cm = np.mean(X[:10], axis=0); cm /= np.linalg.norm(cm) or 1
        strip = lambda a: unit(a - cm * float((a * cm).sum()))
        O = [strip(a) for a in O]; X = [strip(a) for a in X[10:]]
    h, w = O[0].shape; size = (2 * h, 2 * w)
    F = lambda a: np.fft.rfft2(a, size); inv = lambda a: np.fft.irfft2(a, size)
    m = np.ones((h, w)); Fm = F(m); n = inv(Fm * np.conj(Fm))
    dy = np.minimum(np.arange(2 * h), 2 * h - np.arange(2 * h))[:, None]
    dx = np.minimum(np.arange(2 * w), 2 * w - np.arange(2 * w))[None, :]
    ok = (n >= keep[0] * h * w) & (dy <= h // 2) & (dx <= w // keep[1])
    T = [(np.conj(F(b)), np.conj(F(b * b))) for b in O]
    def scores(a, skip=None):
        best = np.full(len(T), -1.0)
        for deg in angles:
            r = rotate(a, deg); Fa, Fa2 = F(r), F(r * r); ea = inv(Fa2 * np.conj(Fm))
            for k, (cb, cb2) in enumerate(T):
                if k == skip:
                    continue
                v = inv(Fa * cb) / np.sqrt(np.maximum(ea * inv(Fm * cb2), 1e-9))
                best[k] = max(best[k], v[ok].max())
        return np.sort(best)[::-1]
    S = [scores(a, i) for i, a in enumerate(O)]; I = [scores(a) for a in X]
    for agg, k in (('best1', 1), ('top3', 3)):
        s = np.array([v[:k].mean() for v in S]); i = np.array([v[:k].mean() for v in I])
        gap = (s.mean() - i.mean()) / np.sqrt((s.var() + i.var()) / 2)
        res = ['%d/%d' % ((s > t).sum(), len(s)) for t in (i.max(), i.max() + 0.02)]
        print('%-26s %-5s own %.3f..%.3f med %.3f | other med %.3f max %.3f | d %.2f | own accepted above max-other %s, with margin %s | %.0fs'
              % (name, agg, s.min(), s.max(), np.median(s), np.median(i), i.max(), gap, res[0], res[1], time.time() - t0), flush=True)

ALL = {
    'plain': {}, 'ratio': dict(ratio=True), 'fine 0-3': dict(lo=0, hi=3), 'mid 1-3': dict(lo=1, hi=3), 'wide 1-8': dict(lo=1, hi=8),
    'rows48': dict(rows=48), 'local': dict(local=True), 'common': dict(common=True),
    'rot': dict(angles=(0, -7, 7, -14, 14)),
    'common+local': dict(common=True, local=True), 'common+wide': dict(common=True, hi=8),
    'common+rot': dict(common=True, angles=(0, -7, 7, -14, 14)),
}
if sys.argv[1:] == ['drift']:               # does similarity between own frames depend on how close in time they are?
    for common in (False, True):
        O = [prep(f, 1, 5, False, 60, False) for f in own]; X = [prep(f, 1, 5, False, 60, False) for f in other]
        if common:
            cm = np.mean(X[:10], axis=0); cm /= np.linalg.norm(cm); O = [unit(a - cm * float((a * cm).sum())) for a in O]; X = [unit(a - cm * float((a * cm).sum())) for a in X[10:]]
        same = np.array([[float((a * b).mean()) for b in O] for a in O])
        lag = lambda lo, hi: np.mean([same[i, j] for i in range(20) for j in range(20) if lo <= abs(i - j) <= hi])
        cross = np.array([[float((a * b).mean()) for b in O] for a in X])
        print('common removed' if common else 'plain', '| unshifted own-own correlation by distance in time: 1-3 %.3f, 4-9 %.3f, 10-19 %.3f | other-own %.3f' % (lag(1, 3), lag(4, 9), lag(10, 19), cross.mean()))
    sys.exit()
for name in (sys.argv[1:] or list(ALL)):
    run(name, **ALL[name])
