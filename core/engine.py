"""Mesin perhitungan SPK: AHP (bobot) + SMART (perangkingan) + SAW (pembanding)."""
import numpy as np

# Random Index Saaty, indeks = ordo matriks
RI = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32,
      8: 1.41, 9: 1.45, 10: 1.49}


def ahp(matrix):
    """Hitung bobot prioritas dan uji konsistensi dari matriks perbandingan berpasangan."""
    A = np.asarray(matrix, dtype=float)
    n = A.shape[0]
    col_sum = A.sum(axis=0)
    norm = A / col_sum
    w = norm.mean(axis=1)
    lambda_max = float((col_sum * w).sum())
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = RI.get(n, 1.49)
    cr = ci / ri if ri > 0 else 0.0
    return {
        "matrix": A.tolist(),
        "col_sum": col_sum.tolist(),
        "normalized": norm.tolist(),
        "weights": w.tolist(),
        "lambda_max": lambda_max,
        "ci": ci,
        "ri": ri,
        "cr": cr,
        "konsisten": cr <= 0.10,
    }


def smart_utility(X, types):
    """Utilitas linear SMART: benefit (x-min)/(max-min), cost (max-x)/(max-min)."""
    X = np.asarray(X, dtype=float)
    U = np.zeros_like(X)
    for j, t in enumerate(types):
        col = X[:, j]
        lo, hi = col.min(), col.max()
        if hi == lo:
            U[:, j] = 1.0
        elif t == "benefit":
            U[:, j] = (col - lo) / (hi - lo)
        else:
            U[:, j] = (hi - col) / (hi - lo)
    return U


def saw_normalize(X, types):
    """Normalisasi SAW: benefit x/max, cost min/x (nilai 0 digeser +1 agar tidak membagi nol)."""
    X = np.asarray(X, dtype=float)
    R = np.zeros_like(X)
    for j, t in enumerate(types):
        col = X[:, j]
        if t == "benefit":
            R[:, j] = col / col.max() if col.max() > 0 else 0
        else:
            if col.min() <= 0:
                col = col - col.min() + 1
            R[:, j] = col.min() / col
    return R


def rank_of(scores):
    """Peringkat 1..n (skor terbesar = 1); seri diberi peringkat sama."""
    s = np.asarray(scores, dtype=float)
    order = np.argsort(-s, kind="stable")
    ranks = np.empty(len(s), dtype=int)
    for pos, idx in enumerate(order):
        if pos > 0 and np.isclose(s[idx], s[order[pos - 1]]):
            ranks[idx] = ranks[order[pos - 1]]
        else:
            ranks[idx] = pos + 1
    return ranks.tolist(), order.tolist()


def spearman(r1, r2):
    r1, r2 = np.asarray(r1, float), np.asarray(r2, float)
    n = len(r1)
    if n < 2:
        return 1.0
    d2 = ((r1 - r2) ** 2).sum()
    return float(1 - 6 * d2 / (n * (n ** 2 - 1)))


def hitung(X, types, weights):
    X = np.asarray(X, dtype=float)
    w = np.asarray(weights, dtype=float)
    U = smart_utility(X, types)
    agg = U * w
    smart = agg.sum(axis=1)
    R = saw_normalize(X, types)
    saw_w = R * w
    saw = saw_w.sum(axis=1)
    rank_smart, order = rank_of(smart)
    rank_saw, _ = rank_of(saw)
    return {
        "utility": U.tolist(),
        "aggregation": agg.tolist(),
        "smart": smart.tolist(),
        "saw_norm": R.tolist(),
        "saw_weighted": saw_w.tolist(),
        "saw": saw.tolist(),
        "rank_smart": rank_smart,
        "rank_saw": rank_saw,
        "order": order,
        "spearman": spearman(rank_smart, rank_saw),
    }


def sensitivitas(X, types, weights, target, steps=11):
    """Analisis One-At-a-Time: bobot kriteria target diubah 0..1, sisanya proporsional."""
    w0 = np.asarray(weights, dtype=float)
    U = smart_utility(X, types)
    sisa = 1.0 - w0[target]
    grid = np.linspace(0, 1, steps)
    hasil = []
    for wk in grid:
        w = w0.copy()
        for j in range(len(w0)):
            if j != target:
                w[j] = w0[j] * (1 - wk) / sisa if sisa > 1e-9 else (1 - wk) / (len(w0) - 1)
        w[target] = wk
        hasil.append((U @ w).tolist())
    return grid.tolist(), hasil
