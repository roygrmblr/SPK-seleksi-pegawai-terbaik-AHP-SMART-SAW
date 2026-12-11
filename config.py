import os

# Koneksi MySQL/MariaDB. Bisa diganti lewat variabel lingkungan SPK_DB_URL.
DB_URL = os.environ.get(
    "SPK_DB_URL",
    "mysql+pymysql://spk:123@localhost:3306/spk?charset=utf8mb4",
)

APP_NAME = "SPK Seleksi Pegawai Terbaik"
PERUSAHAAN = "PT Sentosa Karya Mandiri"
PERIODE = "Tahun Penilaian 2026"
SECRET_KEY = os.environ.get("SPK_SECRET", "spk-pegawai-terbaik-unpam")

DOSEN = "Ahmad Fauzi, S.Kom., M.Kom."
MATA_KULIAH = "Sistem Pendukung Keputusan"
ANGGOTA = [  # urut nama A-Z
    ("231011450119", "Afiq Nur Izza Addakhil"),
    ("231011450421", "Darmawan"),
    ("221011402568", "Muhammad Abdillah"),
    ("231011450485", "Naza Rudin"),
    ("231011450102", "Royan Alfa Rezza"),
]
