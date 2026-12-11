"""Isi ulang database dengan data studi kasus PT Sentosa Karya Mandiri.

Jalankan: python seed.py
Perhatian: seluruh tabel aplikasi dihapus lalu dibuat ulang.
"""
from sqlalchemy.engine import make_url
from sqlalchemy.exc import OperationalError

import config
from core.models import (Base, Kriteria, Pegawai, Penilaian, PerbandinganAHP,
                         SessionLocal, engine)

KRITERIA = [
    ("C1", "Kualitas Hasil Kerja", "benefit", "Skor 1-100",
     "Ketepatan, kerapian, dan capaian target pekerjaan menurut atasan langsung."),
    ("C2", "Kehadiran", "benefit", "Persen (%)",
     "Persentase hari hadir tepat waktu selama satu tahun penilaian."),
    ("C3", "Tanggung Jawab", "benefit", "Skor 1-100",
     "Kesanggupan menyelesaikan tugas tanpa diingatkan dan menjaga aset kantor."),
    ("C4", "Kerja Sama Tim", "benefit", "Skor 1-100",
     "Penilaian 360 derajat dari rekan satu divisi dan divisi lain."),
    ("C5", "Pelanggaran Disiplin", "cost", "Kali per tahun",
     "Jumlah teguran tertulis, keterlambatan berat, dan pelanggaran SOP."),
]

# Matriks perbandingan berpasangan (segitiga atas), urutan prioritas C1 > C2 > C3 > C4 > C5
AHP = {
    ("C1", "C2"): 2, ("C1", "C3"): 3, ("C1", "C4"): 4, ("C1", "C5"): 5,
    ("C2", "C3"): 2, ("C2", "C4"): 3, ("C2", "C5"): 4,
    ("C3", "C4"): 2, ("C3", "C5"): 3,
    ("C4", "C5"): 2,
}

PEGAWAI = [
    # nip, nama, jabatan, divisi, tgl masuk, [C1, C2, C3, C4, C5]
    ("SKM-2019-014", "Andini Rahmawati", "Staf Administrasi", "Keuangan", "2019-03-11", [88, 97, 85, 82, 2]),
    ("SKM-2020-021", "Bayu Pratama", "Teknisi Mesin", "Operasional", "2020-07-01", [92, 93, 88, 79, 2]),
    ("SKM-2018-007", "Citra Lestari", "Staf Rekrutmen", "HRD", "2018-01-15", [85, 98, 90, 91, 1]),
    ("SKM-2021-032", "Dimas Saputra", "Sales Executive", "Pemasaran", "2021-02-22", [95, 89, 80, 85, 3]),
    ("SKM-2019-018", "Eka Wulandari", "Customer Service", "Pelayanan", "2019-09-02", [83, 96, 87, 93, 1]),
    ("SKM-2022-040", "Fajar Nugroho", "Staf Gudang", "Operasional", "2022-05-09", [78, 91, 76, 80, 4]),
    ("SKM-2017-003", "Gita Maharani", "Akuntan", "Keuangan", "2017-08-14", [90, 95, 92, 84, 1]),
    ("SKM-2018-010", "Hendra Wijaya", "Supervisor Produksi", "Operasional", "2018-04-23", [87, 94, 89, 88, 2]),
    ("SKM-2020-025", "Indah Permatasari", "Staf IT Support", "Teknologi Informasi", "2020-11-16", [91, 92, 86, 90, 1]),
    ("SKM-2021-036", "Joko Susilo", "Driver Distribusi", "Operasional", "2021-10-04", [80, 88, 78, 83, 5]),
]


def run():
    try:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
    except OperationalError as exc:
        url = make_url(config.DB_URL)
        port = url.port if url.port is not None else 3306
        print(
            f"Koneksi database gagal (host={url.host}, port={port}, "
            f"user={url.username}). Periksa apakah service MySQL sedang "
            f"berjalan dan dapat dijangkau. Detail: {exc.orig}"
        )
        raise SystemExit(1) from None

    with SessionLocal() as db:
        kmap = {}
        for kode, nama, atr, sat, ket in KRITERIA:
            k = Kriteria(kode=kode, nama=nama, atribut=atr, satuan=sat, keterangan=ket)
            db.add(k)
            kmap[kode] = k
        db.flush()
        for (a, b), v in AHP.items():
            db.add(PerbandinganAHP(kriteria_i=kmap[a].id, kriteria_j=kmap[b].id, nilai=v))
        for nip, nama, jab, div, tgl, nilai in PEGAWAI:
            p = Pegawai(nip=nip, nama=nama, jabatan=jab, divisi=div, tgl_masuk=tgl)
            db.add(p)
            db.flush()
            for (kode, *_), v in zip(KRITERIA, nilai):
                db.add(Penilaian(pegawai_id=p.id, kriteria_id=kmap[kode].id, nilai=v))
        db.commit()
    print(f"Seed selesai: {len(KRITERIA)} kriteria, {len(PEGAWAI)} pegawai, {len(AHP)} perbandingan AHP.")


if __name__ == "__main__":
    run()
