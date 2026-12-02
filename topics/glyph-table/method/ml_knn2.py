"""Round 2 of the ML reader for "?" glyphs (added 2026-12-02; round 1 = ml_knn.py, kept unchanged).
Pre-registration: results/preregistration-ml2-2026-12.md.

Changes from round 1 (both chosen after seeing round 1's held-out errors):
- Size back in the feature: the round-1 feature plus BETA * log(height in pt) and BETA * log(width in pt).
- A "not a character" class (NON): first-month shapes that the first-month table itself leaves as "?"
  when it reads the first month (decorations, marks, pieces that are no character in the truth).
  An answer of NON is written "?".
Training otherwise as round 1 (first month's confirmed glyphs, at most CAP per class, AUG augmented copies,
seed 0). Classification in batches. Needs numpy.
"""
import random, unicodedata
import numpy as np

GRID, ASPECT, AUG, CAP, FLIP, SCALE = 20, 0.5, 4, 30, 0.1, 8.0
NON = "\x00NON"
NEGCAP = 300          # at most this many NON shapes before augmentation

def array(b):
    w, h, rows = b[4], b[5], b[6]
    if not w or not h or not rows: return None
    nb = (w + 7) // 8
    bits = np.unpackbits(np.frombuffer(b"".join(r.to_bytes(nb, "little") for r in rows), dtype=np.uint8), bitorder="little")
    return bits.reshape(h, nb * 8)[:, :w].astype(np.float32)

def _img(a):
    h, w = a.shape; s = max(h, w)
    canvas = np.zeros((s, s), dtype=np.float32); oy, ox = (s - h) // 2, (s - w) // 2
    canvas[oy:oy + h, ox:ox + w] = a
    idx = np.arange(s) * GRID // s
    out = np.zeros((GRID, GRID), dtype=np.float32); cnt = np.zeros((GRID, GRID), dtype=np.float32)
    np.add.at(out, (idx[:, None], idx[None, :]), canvas); np.add.at(cnt, (idx[:, None], idx[None, :]), 1)
    img = (out / np.maximum(cnt, 1)).ravel(); n = np.linalg.norm(img)
    return img / n if n else img

def feature_from_array(a, beta):
    h, w = a.shape
    return np.concatenate([_img(a), [ASPECT * np.log(w / h), beta * np.log(h / SCALE), beta * np.log(w / SCALE)]]).astype(np.float32)

def feature(b, beta):
    a = array(b)
    return None if a is None or not a.any() else feature_from_array(a, beta)

def _augment(a, rng):
    h, w = a.shape; f = rng.uniform(0.6, 1.25)
    nh, nw = max(1, round(h * f)), max(1, round(w * f))
    ys = np.minimum((np.arange(nh) / f).astype(int), h - 1); xs = np.minimum((np.arange(nw) / f).astype(int), w - 1)
    b = a[ys][:, xs].copy(); p = np.pad(b, 1)
    edge = (p[1:-1, 1:-1] != p[:-2, 1:-1]) | (p[1:-1, 1:-1] != p[2:, 1:-1]) | (p[1:-1, 1:-1] != p[1:-1, :-2]) | (p[1:-1, 1:-1] != p[1:-1, 2:])
    flip = edge & (np.array([[rng.random() < FLIP for _ in range(nw)] for _ in range(nh)]).reshape(nh, nw))
    b[flip] = 1 - b[flip]
    return b

class KNN2:
    def __init__(self, labelled, negatives, beta, seed=0):
        """labelled: [(bitmap, char)]; negatives: [bitmap] (NON class)."""
        rng = random.Random(seed); by = {}
        for b, c in labelled: by.setdefault(c, []).append(b)
        negs = negatives[:]; rng.shuffle(negs); by[NON] = negs[:NEGCAP]
        X, y = [], []
        for c in sorted(by):
            bs = by[c][:]
            if c != NON: rng.shuffle(bs); bs = bs[:CAP]
            for b in bs:
                a = array(b)
                if a is None or not a.any(): continue
                X.append(feature_from_array(a, beta)); y.append(c)
                for _ in range(AUG):
                    aa = _augment(a, rng)
                    if aa.any(): X.append(feature_from_array(aa, beta)); y.append(c)
        self.beta = beta; self.X = np.stack(X); self.y = y
        keys = [NON if c == NON else unicodedata.normalize("NFKC", c) for c in y]
        names = sorted(set(keys)); self.kid = np.array([names.index(k) for k in keys])
        self.sq = (self.X ** 2).sum(1)

    def classify_many(self, bitmaps, chunk=256):
        """[(char or None, d1, d2)] for each bitmap; char NON = not a character."""
        feats = [feature(b, self.beta) for b in bitmaps]
        ok = [i for i, f in enumerate(feats) if f is not None]
        out = [(None, float("inf"), float("inf"))] * len(bitmaps)
        for s in range(0, len(ok), chunk):
            idx = ok[s:s + chunk]; F = np.stack([feats[i] for i in idx])
            D = np.sqrt(np.maximum(self.sq[None, :] - 2 * F @ self.X.T + (F ** 2).sum(1)[:, None], 0))
            i1 = D.argmin(1)
            for r, i in enumerate(idx):
                k = self.kid[i1[r]]
                d2 = float(np.where(self.kid != k, D[r], np.inf).min())
                out[i] = (self.y[i1[r]], float(D[r, i1[r]]), d2)
        return out

def accept(d1, d2, D, rho):
    return d1 <= D and d1 <= rho * d2
