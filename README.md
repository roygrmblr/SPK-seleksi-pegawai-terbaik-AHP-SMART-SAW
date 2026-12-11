# SPK Seleksi Pegawai Terbaik (AHP + SMART, pembanding SAW)

Aplikasi web Sistem Pendukung Keputusan untuk memilih pegawai terbaik pada studi kasus
PT Sentosa Karya Mandiri (perusahaan simulasi). Dikembangkan dari template aplikasi SMART DSS
dosen pengampu (folder `Aplikasi_SPK_SMART`), dengan basis data MySQL/MariaDB.

- **AHP**: bobot kriteria dari matriks perbandingan berpasangan skala Saaty + uji konsistensi (CR ≤ 0,10).
- **SMART**: utilitas linear 0–1 per kriteria, skor akhir = Σ bobot × utilitas.
- **SAW**: perhitungan pembanding, kesesuaian urutan diukur dengan korelasi Spearman.
- Analisis sensitivitas One-At-a-Time, ekspor Excel, simpan riwayat hasil.

## Menjalankan

```bash
pip install -r requirements.txt
python seed.py        # buat tabel + isi data contoh (menghapus data lama)
python app.py         # buka http://127.0.0.1:5000
```

Koneksi default: `mysql+pymysql://spk:123@localhost:3308/spk`. Ganti lewat variabel lingkungan
`SPK_DB_URL` bila perlu. Alternatif seed: impor `database/spk.sql`.

## Struktur

```
app.py              routing Flask + grafik
config.py           koneksi DB, identitas kelompok
seed.py             data contoh (5 kriteria, 10 pegawai, matriks AHP)
core/engine.py      AHP, SMART, SAW, Spearman, sensitivitas
core/models.py      tabel: pegawai, kriteria, penilaian, perbandingan_ahp, hasil_seleksi
core/service.py     ambil data DB jadi matriks
templates/, static/ antarmuka
tools/screenshot.py screenshot otomatis (Playwright)
database/spk.sql    dump basis data
```

## Kelompok

Dosen pengampu: Ahmad Fauzi, S.Kom., M.Kom.

| NIM | Nama |
|---|---|
| 231011450119 | Afiq Nur Izza Addakhil |
| 231011450421 | Darmawan |
| 221011402568 | Muhammad Abdillah |
| 231011450485 | Naza Rudin |
| 231011450102 | Royan Alfa Rezza |
