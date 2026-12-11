"""Ambil data dari database dan susun menjadi matriks untuk mesin perhitungan."""
import numpy as np

from core import engine as eng
from core.models import Kriteria, Pegawai, Penilaian, PerbandinganAHP


def muat(db):
    kriteria = db.query(Kriteria).order_by(Kriteria.kode).all()
    pegawai = db.query(Pegawai).order_by(Pegawai.nama).all()
    nilai = {(n.pegawai_id, n.kriteria_id): n.nilai for n in db.query(Penilaian).all()}
    X = [[nilai.get((p.id, k.id), 0.0) for k in kriteria] for p in pegawai]
    return kriteria, pegawai, X


def matriks_ahp(db, kriteria):
    n = len(kriteria)
    idx = {k.id: i for i, k in enumerate(kriteria)}
    A = np.ones((n, n))
    for row in db.query(PerbandinganAHP).all():
        if row.kriteria_i in idx and row.kriteria_j in idx:
            i, j = idx[row.kriteria_i], idx[row.kriteria_j]
            A[i, j] = row.nilai
            A[j, i] = 1.0 / row.nilai
    return A


def analisis(db):
    kriteria, pegawai, X = muat(db)
    if len(kriteria) < 2 or len(pegawai) < 2:
        return None
    a = eng.ahp(matriks_ahp(db, kriteria))
    types = [k.atribut for k in kriteria]
    h = eng.hitung(X, types, a["weights"])
    return {"kriteria": kriteria, "pegawai": pegawai, "X": X, "types": types,
            "ahp": a, "hasil": h}


def fmt_saaty(v):
    if v >= 1:
        return f"{v:g}"
    return f"1/{round(1 / v):g}"
