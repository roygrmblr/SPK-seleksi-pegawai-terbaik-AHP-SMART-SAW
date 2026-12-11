"""Ambil screenshot setiap halaman untuk laporan. Server harus berjalan di :5000."""
import os
import sys

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5000"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "screenshots")
os.makedirs(OUT, exist_ok=True)

HALAMAN = [
    ("01_beranda", "/", None),
    ("02_pegawai", "/pegawai", None),
    ("03_kriteria", "/kriteria", None),
    ("04_penilaian", "/penilaian", None),
    ("05_bobot_ahp", "/bobot", None),
    ("06_hasil_peringkat", "/hasil#rank", None),
    ("07_hasil_matriks", "/hasil#matriks", None),
    ("08_hasil_utilitas", "/hasil#util", None),
    ("09_hasil_nilai_akhir", "/hasil#agregasi", None),
    ("10_hasil_saw", "/hasil#saw", None),
    ("11_hasil_sensitivitas", "/hasil#sens", None),
    ("12_riwayat", "/riwayat", "simpan"),
    ("13_tentang", "/tentang", None),
]

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    for nama, url, pra in HALAMAN:
        if pra == "simpan":
            pg.goto(BASE + "/hasil")
            pg.click("text=Simpan hasil")
            pg.wait_for_load_state("networkidle")
        pg.goto(BASE + url)
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.querySelectorAll('.pesan').forEach(e => e.remove())") if pra is None else None
        pg.screenshot(path=os.path.join(OUT, nama + ".png"), full_page=True)
        print("ok", nama)
    b.close()
