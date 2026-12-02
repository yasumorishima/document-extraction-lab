"""A small machine-learning reader for glyphs the table leaves as "?" (added 2026-12-02).

Trained on the same confirmed glyphs as the table (the first month), nothing else.
Pre-registration: results/preregistration-ml-2026-12.md.

Feature: the glyph bitmap placed in a square of its longer side, averaged down to
GRID x GRID (so size no longer matters), scaled to length 1, plus ASPECT * log(width/height).
Augmentation: each training glyph is also resampled to a random size (factor 0.6-1.25)
and has boundary pixels flipped with probability 0.1, AUG times (fixed seed).
Classifier: nearest neighbour (Euclidean). For a glyph it returns
  (char of the nearest neighbour, d1 = its distance, d2 = distance of the nearest
   neighbour of a different character (NFKC)).
At most CAP confirmed glyphs per character are kept (fixed seed) before augmentation.
Needs numpy.
"""
import random, unicodedata
import numpy as np

GRID, ASPECT, AUG, CAP, FLIP = 20, 0.5, 4, 30, 0.1

def _array(b):
    w, h, rows = b[4], b[5], b[6]
    if not w or not h or not rows: return None
    return np.array([[(r >> c) & 1 for c in range(w)] for r in rows], dtype=np.float32)

def feature_from_array(a):
    h, w = a.shape
    s = max(h, w)
    canvas = np.zeros((s, s), dtype=np.float32)
    oy, ox = (s - h) // 2, (s - w) // 2
    canvas[oy:oy + h, ox:ox + w] = a
    idx = (np.arange(s) * GRID // s)
    out = np.zeros((GRID, GRID), dtype=np.float32); cnt = np.zeros((GRID, GRID), dtype=np.float32)
    np.add.at(out, (idx[:, None], idx[None, :]), canvas)
    np.add.at(cnt, (idx[:, None], idx[None, :]), 1)
    img = (out / np.maximum(cnt, 1)).ravel()
    n = np.linalg.norm(img)
    img = img / n if n else img
    return np.concatenate([img, [ASPECT * np.log(w / h)]]).astype(np.float32)

def feature(b):
    a = _array(b)
    return None if a is None or not a.any() else feature_from_array(a)

def _augment(a, rng):
    h, w = a.shape; f = rng.uniform(0.6, 1.25)
    nh, nw = max(1, round(h * f)), max(1, round(w * f))
    ys = np.minimum((np.arange(nh) / f).astype(int), h - 1); xs = np.minimum((np.arange(nw) / f).astype(int), w - 1)
    b = a[ys][:, xs].copy()
    p = np.pad(b, 1)
    edge = (p[1:-1, 1:-1] != p[:-2, 1:-1]) | (p[1:-1, 1:-1] != p[2:, 1:-1]) | (p[1:-1, 1:-1] != p[1:-1, :-2]) | (p[1:-1, 1:-1] != p[1:-1, 2:])
    flip = edge & (np.array([[rng.random() < FLIP for _ in range(nw)] for _ in range(nh)]))
    b[flip] = 1 - b[flip]
    return b

class KNN:
    def __init__(self, labelled, seed=0):
        """labelled: list of (bitmap, char) from read_page.labelled_glyphs."""
        rng = random.Random(seed); by = {}
        for b, c in labelled: by.setdefault(c, []).append(b)
        X, y = [], []
        for c in sorted(by):
            bs = by[c][:]; rng.shuffle(bs)
            for b in bs[:CAP]:
                a = _array(b)
                if a is None or not a.any(): continue
                X.append(feature_from_array(a)); y.append(c)
                for _ in range(AUG):
                    aa = _augment(a, rng)
                    if aa.any(): X.append(feature_from_array(aa)); y.append(c)
        self.X = np.stack(X); self.y = y
        self.key = [unicodedata.normalize("NFKC", c) for c in y]
        self.sq = (self.X ** 2).sum(1)

    def classify(self, b):
        """(char, d1, d2) or (None, inf, inf) for an empty glyph."""
        f = feature(b)
        if f is None: return None, float("inf"), float("inf")
        d = np.sqrt(np.maximum(self.sq - 2 * self.X @ f + (f ** 2).sum(), 0))
        i = int(d.argmin()); k = self.key[i]
        near = np.argpartition(d, min(200, len(d) - 1))[:200]
        other = sorted((d[j], j) for j in near if self.key[j] != k)
        other = [j for _, j in other]
        if other: d2 = float(d[other[0]])
        else:
            mask = np.array([x != k for x in self.key]); d2 = float(d[mask].min()) if mask.any() else float("inf")
        return self.y[i], float(d[i]), d2

def accept(d1, d2, D, rho):
    return d1 <= D and d1 <= rho * d2
