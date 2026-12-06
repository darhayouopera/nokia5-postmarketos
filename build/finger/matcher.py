"""Fingerprint comparison for the nd1 sensor: band-pass, removal of the sensor's common pattern,
normalised correlation over shifts; the score is the mean of the three best templates."""
import numpy as np

SIZE = (128, 256)              # FFT size: holds the full linear correlation of two 59x126 images

def box(a, r):
    p = np.pad(a, r, mode='edge'); c = np.pad(p.cumsum(0).cumsum(1), ((1, 0), (1, 0))); k = 2 * r + 1
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)

def unit(d):
    d = d - d.mean()
    return d / (d.std() or 1.0)

def prepare(base, frame):
    """base, frame: (60, 128) raw words -> (59, 126) image, sensor pattern still included"""
    base = np.asarray(base, float); frame = np.asarray(frame, float)
    d = (base - frame)[1:, 2:]
    d = d - np.median(d, axis=0); d = d - np.median(d, axis=1)[:, None]
    d = box(d, 1) - box(d, 8)
    return unit(np.clip(unit(d), -3, 3))

def common_pattern(images):
    c = np.mean(images, axis=0)
    return c / (np.linalg.norm(c) or 1.0)

def strip(image, common):
    return unit(image - common * float((image * common).sum()))

_F = lambda a: np.fft.rfft2(a, SIZE)
_inv = lambda a: np.fft.irfft2(a, SIZE)
H, W = 59, 126
_mask = _F(np.ones((H, W)))
_overlap = _inv(_mask * np.conj(_mask))
_dy = np.minimum(np.arange(SIZE[0]), SIZE[0] - np.arange(SIZE[0]))[:, None]
_dx = np.minimum(np.arange(SIZE[1]), SIZE[1] - np.arange(SIZE[1]))[None, :]
_ok = (_overlap >= 0.5 * H * W) & (_dy <= H // 2) & (_dx <= W // 3)

def template(image):
    """what is kept for comparisons against a stripped image"""
    return np.conj(_F(image)), np.conj(_F(image * image))

def similarities(image, templates):
    """best correlation of a stripped image with every template"""
    fa, fa2 = _F(image), _F(image * image)
    ea = _inv(fa2 * np.conj(_mask))
    out = []
    for cb, cb2 in templates:
        v = _inv(fa * cb) / np.sqrt(np.maximum(ea * _inv(_mask * cb2), 1e-9))
        out.append(float(v[_ok].max()))
    return np.array(out)

def score(image, templates, enough=None):
    """mean of the three best similarities. With `enough` it stops as soon as that value is reached:
    the mean over more templates can only be higher, so the decision is the same."""
    if enough is None:
        return float(np.sort(similarities(image, templates))[::-1][:3].mean())
    fa, fa2 = _F(image), _F(image * image)
    ea = _inv(fa2 * np.conj(_mask))
    best = []
    for cb, cb2 in templates:
        v = _inv(fa * cb) / np.sqrt(np.maximum(ea * _inv(_mask * cb2), 1e-9))
        best = sorted(best + [float(v[_ok].max())], reverse=True)[:3]
        if len(best) == 3 and sum(best) / 3 >= enough:
            break
    return sum(best) / len(best)
