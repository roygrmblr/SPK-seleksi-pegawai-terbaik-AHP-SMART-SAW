import base64
import io
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from flask import (Flask, abort, flash, redirect, render_template, request,
                   send_file, url_for)
from sqlalchemy import func

import config
from core import engine as eng
from core.models import (HasilSeleksi, Kriteria, Pegawai, Penilaian,
                         PerbandinganAHP, SessionLocal, init_db)
from core.service import analisis, fmt_saaty, matriks_ahp, muat

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
init_db()

WARNA = {"utama": "#1E5B57", "aksen": "#C8862A", "garis": "#E3DED4",
         "teks": "#23262B", "redup": "#646B73", "pudar": "#A9C7C2"}
SKALA = [9, 8, 7, 6, 5, 4, 3, 2, 1, 1/2, 1/3, 1/4, 1/5, 1/6, 1/7, 1/8, 1/9]
VERBAL = {1: "sama penting", 2: "antara sama dan sedikit lebih", 3: "sedikit lebih penting",
          4: "antara sedikit dan cukup", 5: "cukup lebih penting", 6: "antara cukup dan sangat",
          7: "sangat lebih penting", 8: "antara sangat dan mutlak", 9: "mutlak lebih penting"}


@app.context_processor
def inject():
    return {"cfg": config, "fmt_saaty": fmt_saaty, "now": datetime.now()}


def png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def gaya_sumbu(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(WARNA["garis"])
    ax.tick_params(colors=WARNA["redup"], labelsize=9)
    ax.grid(axis="x", color=WARNA["garis"], linewidth=0.8)
    ax.set_axisbelow(True)


def grafik_skor(a):
    h = a["hasil"]
    order = h["order"][::-1]
    nama = [a["pegawai"][i].nama for i in order]
    skor = [h["smart"][i] for i in order]
    warna = [WARNA["aksen"] if i == h["order"][0] else WARNA["utama"] for i in order]
    fig, ax = plt.subplots(figsize=(7.2, 0.42 * len(nama) + 0.6))
    bars = ax.barh(nama, skor, color=warna, height=0.62)
    for b, s in zip(bars, skor):
        ax.text(b.get_width() + 0.01, b.get_y() + b.get_height() / 2, f"{s:.4f}",
                va="center", fontsize=8.5, color=WARNA["teks"])
    ax.set_xlim(0, max(skor) * 1.15)
    ax.set_xlabel("Skor akhir SMART", color=WARNA["redup"], fontsize=9)
    gaya_sumbu(ax)
    return png(fig)


def grafik_sensitivitas(a, target):
    X, types, w = a["X"], a["types"], a["ahp"]["weights"]
    grid, hasil = eng.sensitivitas(X, types, w, target)
    top = a["hasil"]["order"][:5]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    palet = [WARNA["aksen"], WARNA["utama"], "#4F8A84", "#7FAFA9", "#B9D3CF"]
    for c, i in zip(palet, top):
        ax.plot(grid, [r[i] for r in hasil], color=c, linewidth=2, marker="o", markersize=3,
                label=a["pegawai"][i].nama)
    ax.axvline(w[target], color=WARNA["redup"], linestyle="--", linewidth=1)
    ax.text(w[target] + 0.01, ax.get_ylim()[1] * 0.97, f"bobot AHP {w[target]:.4f}",
            fontsize=8, color=WARNA["redup"], va="top")
    ax.set_xlabel(f"Bobot {a['kriteria'][target].kode} {a['kriteria'][target].nama}",
                  color=WARNA["redup"], fontsize=9)
    ax.set_ylabel("Skor SMART", color=WARNA["redup"], fontsize=9)
    gaya_sumbu(ax)
    ax.grid(axis="y", color=WARNA["garis"], linewidth=0.8)
    ax.legend(fontsize=8, frameon=False, loc="best")
    return png(fig)


# ---------------------------------------------------------------- Beranda
@app.route("/")
def beranda():
    with SessionLocal() as db:
        a = analisis(db)
        terakhir = db.query(func.max(HasilSeleksi.disimpan)).scalar()
    grafik = grafik_skor(a) if a else None
    return render_template("beranda.html", a=a, grafik=grafik, terakhir=terakhir, aktif="beranda")


# ---------------------------------------------------------------- Pegawai
@app.route("/pegawai")
def pegawai():
    with SessionLocal() as db:
        data = db.query(Pegawai).order_by(Pegawai.nama).all()
        edit = db.get(Pegawai, request.args.get("edit", type=int)) if request.args.get("edit") else None
    return render_template("pegawai.html", data=data, edit=edit, aktif="pegawai")


@app.route("/pegawai/simpan", methods=["POST"])
def pegawai_simpan():
    f = request.form
    with SessionLocal() as db:
        pid = f.get("id", type=int)
        p = db.get(Pegawai, pid) if pid else Pegawai()
        dup = db.query(Pegawai).filter(Pegawai.nip == f["nip"].strip(), Pegawai.id != (pid or 0)).first()
        if dup:
            flash(f"NIP {f['nip']} sudah dipakai {dup.nama}.", "salah")
            return redirect(url_for("pegawai"))
        p.nip, p.nama = f["nip"].strip(), f["nama"].strip()
        p.jabatan, p.divisi, p.tgl_masuk = f["jabatan"].strip(), f["divisi"].strip(), f.get("tgl_masuk") or None
        if not pid:
            db.add(p)
            db.flush()
            for k in db.query(Kriteria).all():
                db.add(Penilaian(pegawai_id=p.id, kriteria_id=k.id, nilai=0))
        db.commit()
        flash(f"Data {p.nama} tersimpan." + ("" if pid else " Isi nilainya di menu Penilaian."), "ok")
    return redirect(url_for("pegawai"))


@app.route("/pegawai/<int:pid>/hapus", methods=["POST"])
def pegawai_hapus(pid):
    with SessionLocal() as db:
        p = db.get(Pegawai, pid) or abort(404)
        db.query(HasilSeleksi).filter_by(pegawai_id=pid).delete()
        db.delete(p)
        db.commit()
        flash(f"{p.nama} dihapus beserta nilainya.", "ok")
    return redirect(url_for("pegawai"))


# ---------------------------------------------------------------- Kriteria
@app.route("/kriteria")
def kriteria():
    with SessionLocal() as db:
        data = db.query(Kriteria).order_by(Kriteria.kode).all()
        a = analisis(db)
        edit = db.get(Kriteria, request.args.get("edit", type=int)) if request.args.get("edit") else None
    bobot = {k.id: a["ahp"]["weights"][i] for i, k in enumerate(a["kriteria"])} if a else {}
    return render_template("kriteria.html", data=data, edit=edit, bobot=bobot, aktif="kriteria")


@app.route("/kriteria/simpan", methods=["POST"])
def kriteria_simpan():
    f = request.form
    with SessionLocal() as db:
        kid = f.get("id", type=int)
        k = db.get(Kriteria, kid) if kid else Kriteria()
        kode = f["kode"].strip().upper()
        if db.query(Kriteria).filter(Kriteria.kode == kode, Kriteria.id != (kid or 0)).first():
            flash(f"Kode {kode} sudah ada.", "salah")
            return redirect(url_for("kriteria"))
        k.kode, k.nama, k.atribut = kode, f["nama"].strip(), f["atribut"]
        k.satuan, k.keterangan = f.get("satuan", "").strip(), f.get("keterangan", "").strip()
        if not kid:
            db.add(k)
            db.flush()
            for p in db.query(Pegawai).all():
                db.add(Penilaian(pegawai_id=p.id, kriteria_id=k.id, nilai=0))
        db.commit()
        flash(f"Kriteria {k.kode} tersimpan." + ("" if kid else " Atur perbandingannya di menu Bobot AHP."), "ok")
    return redirect(url_for("kriteria"))


@app.route("/kriteria/<int:kid>/hapus", methods=["POST"])
def kriteria_hapus(kid):
    with SessionLocal() as db:
        k = db.get(Kriteria, kid) or abort(404)
        db.query(PerbandinganAHP).filter((PerbandinganAHP.kriteria_i == kid) |
                                         (PerbandinganAHP.kriteria_j == kid)).delete()
        db.delete(k)
        db.commit()
        flash(f"Kriteria {k.kode} dihapus.", "ok")
    return redirect(url_for("kriteria"))


# ---------------------------------------------------------------- Penilaian
@app.route("/penilaian", methods=["GET", "POST"])
def penilaian():
    with SessionLocal() as db:
        if request.method == "POST":
            rows = {(n.pegawai_id, n.kriteria_id): n for n in db.query(Penilaian).all()}
            for key, val in request.form.items():
                if not key.startswith("n_"):
                    continue
                _, pid, kid = key.split("_")
                pid, kid = int(pid), int(kid)
                try:
                    v = float(val.replace(",", "."))
                except ValueError:
                    flash(f"Nilai '{val}' bukan angka.", "salah")
                    return redirect(url_for("penilaian"))
                row = rows.get((pid, kid))
                if row:
                    row.nilai = v
                else:
                    db.add(Penilaian(pegawai_id=pid, kriteria_id=kid, nilai=v))
            db.commit()
            flash("Nilai penilaian tersimpan.", "ok")
            return redirect(url_for("penilaian"))
        kriteria_, pegawai_, X = muat(db)
    return render_template("penilaian.html", kriteria=kriteria_, pegawai=pegawai_, X=X, aktif="penilaian")


# ---------------------------------------------------------------- Bobot AHP
@app.route("/bobot", methods=["GET", "POST"])
def bobot():
    with SessionLocal() as db:
        kriteria_ = db.query(Kriteria).order_by(Kriteria.kode).all()
        if request.method == "POST":
            for i, ki in enumerate(kriteria_):
                for kj in kriteria_[i + 1:]:
                    v = float(request.form.get(f"p_{ki.id}_{kj.id}", 1))
                    row = db.query(PerbandinganAHP).filter_by(kriteria_i=ki.id, kriteria_j=kj.id).first()
                    if row:
                        row.nilai = v
                    else:
                        db.add(PerbandinganAHP(kriteria_i=ki.id, kriteria_j=kj.id, nilai=v))
            db.commit()
            r = eng.ahp(matriks_ahp(db, kriteria_))
            if r["konsisten"]:
                flash(f"Perbandingan tersimpan. CR = {r['cr']:.4f}, konsisten.", "ok")
            else:
                flash(f"Perbandingan tersimpan, tetapi CR = {r['cr']:.4f} melebihi 0,10. Tinjau ulang nilainya.", "salah")
            return redirect(url_for("bobot"))
        A = matriks_ahp(db, kriteria_)
    r = eng.ahp(A) if len(kriteria_) >= 2 else None
    return render_template("bobot.html", kriteria=kriteria_, r=r, skala=SKALA, verbal=VERBAL, aktif="bobot")


# ---------------------------------------------------------------- Hasil
@app.route("/hasil")
def hasil():
    with SessionLocal() as db:
        a = analisis(db)
    if not a:
        flash("Butuh minimal 2 pegawai dan 2 kriteria.", "salah")
        return redirect(url_for("beranda"))
    target = min(request.args.get("k", 0, type=int), len(a["kriteria"]) - 1)
    return render_template("hasil.html", a=a, target=target,
                           sens=grafik_sensitivitas(a, target), aktif="hasil")


@app.route("/hasil/simpan", methods=["POST"])
def hasil_simpan():
    with SessionLocal() as db:
        a = analisis(db)
        h = a["hasil"]
        db.query(HasilSeleksi).filter_by(periode=config.PERIODE).delete()
        waktu = datetime.now()
        for i, p in enumerate(a["pegawai"]):
            db.add(HasilSeleksi(periode=config.PERIODE, pegawai_id=p.id, skor_smart=h["smart"][i],
                                skor_saw=h["saw"][i], peringkat=h["rank_smart"][i], disimpan=waktu))
        db.commit()
    flash(f"Hasil {config.PERIODE} disimpan ke tabel hasil_seleksi.", "ok")
    return redirect(url_for("hasil"))


@app.route("/hasil/excel")
def hasil_excel():
    with SessionLocal() as db:
        a = analisis(db)
    h, kr = a["hasil"], a["kriteria"]
    rows = []
    for i in h["order"]:
        p = a["pegawai"][i]
        row = {"Peringkat": h["rank_smart"][i], "NIP": p.nip, "Nama": p.nama, "Jabatan": p.jabatan}
        row.update({k.kode: a["X"][i][j] for j, k in enumerate(kr)})
        row.update({"Skor SMART": round(h["smart"][i], 4), "Skor SAW": round(h["saw"][i], 4),
                    "Peringkat SAW": h["rank_saw"][i]})
        rows.append(row)
    bobot_df = pd.DataFrame({"Kode": [k.kode for k in kr], "Kriteria": [k.nama for k in kr],
                             "Atribut": [k.atribut for k in kr],
                             "Bobot AHP": [round(w, 4) for w in a["ahp"]["weights"]]})
    out = io.BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as xw:
        pd.DataFrame(rows).to_excel(xw, sheet_name="Peringkat", index=False)
        bobot_df.to_excel(xw, sheet_name="Bobot AHP", index=False)
    out.seek(0)
    return send_file(out, as_attachment=True, download_name="Hasil_Seleksi_Pegawai_Terbaik.xlsx")


@app.route("/riwayat")
def riwayat():
    with SessionLocal() as db:
        data = (db.query(HasilSeleksi).join(Pegawai)
                .order_by(HasilSeleksi.periode.desc(), HasilSeleksi.peringkat).all())
        for d in data:
            _ = d.pegawai.nama
    return render_template("riwayat.html", data=data, aktif="riwayat")


@app.route("/tentang")
def tentang():
    return render_template("tentang.html", aktif="tentang")


if __name__ == "__main__":
    app.run(debug=True)
