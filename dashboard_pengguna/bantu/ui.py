"""Isi dan komponen tampilan khusus dashboard pengguna (pelanggan Republik Bersih).

Dashboard ini memakai model dan tema dari folder ../dashboard (inti/), tetapi semua teksnya
ditulis dari sudut pandang pelanggan: tanpa istilah teknis, tanpa pilihan model.
"""
from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path

import streamlit as st

from inti import layanan as L
from inti import tampilan as T
from inti.model import HASIL_DIR, KELAS

CONTOH_DIR = HASIL_DIR.parent / "contoh_data" / "single_test"
AMBANG = 0.70      # di bawah ini hasil ditandai "dipastikan petugas" (sama dengan dashboard utama)

# Harga sengaja dikosongkan (None): isi sesuai pricelist Republik Bersih bila ingin ditampilkan, mis. "Rp35.000".
PAKET = {
    "Easy": dict(
        judul="Kotor ringan", harga=None, ikon="eco", foto="Easy_104.jpg",
        ciri="Sepatu masih cukup bersih, hanya berdebu atau ada noda kecil.",
        layanan="Pencucian standar: bagian atas, sol, dan tali dibersihkan lalu dikeringkan.",
        tips=["Lap sepatu dengan kain lembap setelah dipakai.", "Simpan di tempat kering dan tidak terkena matahari langsung.",
              "Cuci rutin sebelum noda sempat menempel lama."]),
    "Medium": dict(
        judul="Kotor sedang", harga=None, ikon="water_drop", foto="Medium_081.jpg",
        ciri="Ada lumpur atau noda di beberapa bagian sepatu.",
        layanan="Pencucian lebih teliti: noda dan lumpur disikat per bagian, termasuk sela-sela sol.",
        tips=["Bersihkan lumpur yang masih basah sebelum mengering.", "Jangan menjemur sepatu bernoda di bawah matahari terik.",
              "Bawa ke laundry secepatnya agar noda tidak meresap."]),
    "Hard": dict(
        judul="Kotor berat", harga=None, ikon="local_fire_department", foto="Hard_083.jpg",
        ciri="Lumpur atau noda menutupi sebagian besar sepatu, atau warnanya sudah kusam.",
        layanan="Perawatan intensif: pembersihan menyeluruh dan berulang pada noda yang membandel.",
        tips=["Jangan menggosok noda dengan sikat keras di rumah agar bahan tidak rusak.",
              "Keringkan sepatu yang basah dengan cara diangin-anginkan.", "Ceritakan jenis noda (lumpur, oli, cat) saat menyerahkan sepatu."]),
}
WARNA = L.WARNA_KELAS


def harga(kelas: str) -> str:
    return PAKET[kelas]["harga"] or "Sesuai pricelist outlet"


def keyakinan_kata(p: float) -> tuple[str, str]:
    """Probabilitas -> (kata, penjelasan) dalam bahasa sehari-hari."""
    if p >= 0.85:
        return "Sangat yakin", "Foto sepatu terlihat jelas cocok dengan level ini."
    if p >= AMBANG:
        return "Cukup yakin", "Sebagian besar ciri sepatu cocok dengan level ini."
    return "Kurang yakin", "Ciri sepatu berada di antara dua level. Petugas akan memastikan saat sepatu diterima."


CSS = """
<style>
.sapa { background: #FCF6F0; border: 1px solid #EBDCD2; border-radius: 14px; padding: 1.1rem 1.3rem; }
.lvl { border-radius: 16px; padding: 1.4rem 1.5rem; color: #fff; position: relative; overflow: hidden; }
.lvl .t { font-size: .78rem; letter-spacing: .12em; text-transform: uppercase; font-weight: 700; opacity: .9; }
.lvl .k { font-family: Georgia, "Times New Roman", serif; font-size: 2.4rem; font-weight: 700; line-height: 1.1; margin: .3rem 0 .2rem; }
.lvl .s { font-size: 1.05rem; font-weight: 600; }
.lvl p { margin: .6rem 0 0; font-size: .95rem; opacity: .95; }
.lvl .ik { position: absolute; right: 1.2rem; top: 1rem; font-size: 70px; opacity: .22; }
.yk { display: flex; gap: .9rem; align-items: center; background: #FCF6F0; border: 1px solid #EBDCD2; border-radius: 12px; padding: .9rem 1.1rem; }
.yk .bul { flex: none; width: 54px; height: 54px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
  font-weight: 800; font-size: .95rem; color: #7A1C2B; background: conic-gradient(#7A1C2B var(--p), #EADCDC 0); position: relative; }
.yk .bul::before { content: ""; position: absolute; inset: 6px; border-radius: 50%; background: #FCF6F0; }
.yk .bul span { position: relative; }
.yk b { display: block; color: #1F1F1F; }
.yk small { color: #5A5A5A; font-size: .85rem; }
.pkt { background: #FCF6F0; border: 1px solid #EBDCD2; border-radius: 14px; overflow: hidden; height: 100%; }
.pkt .atas { padding: .9rem 1.1rem; color: #fff; display: flex; justify-content: space-between; align-items: center; }
.pkt .atas b { font-family: Georgia, serif; font-size: 1.35rem; }
.pkt .atas span { font-size: .85rem; opacity: .95; }
.pkt .isi { padding: .9rem 1.1rem 1.1rem; font-size: .9rem; color: #1F1F1F; }
.pkt .isi p { margin: 0 0 .55rem; }
.pkt .isi small { color: #5A5A5A; }
.tips { margin: .2rem 0 0; padding-left: 1.1rem; }
.tips li { margin-bottom: .3rem; font-size: .92rem; }
.nota { background: #FFFFFF; border: 1px dashed #C9B3AE; border-radius: 12px; padding: 1rem 1.2rem; font-size: .92rem; }
.nota .br { display: flex; justify-content: space-between; border-bottom: 1px dotted #E2D3CF; padding: .35rem 0; }
.nota .br:last-child { border-bottom: none; }
</style>
"""


def pasang_css() -> None:
    T.pasang_css()
    st.html(CSS)


def kartu_level(kelas: str, sub: str = "", label: str = "Perkiraan level cuci") -> None:
    p = PAKET[kelas]
    st.html(f'<div class="lvl" style="background:linear-gradient(135deg,{WARNA[kelas]},{WARNA[kelas]}CC)">'
            f'<span class="msr ik">{p["ikon"]}</span><div class="t">{html.escape(label)}</div>'
            f'<div class="k">{kelas}</div><div class="s">{html.escape(p["judul"])}</div>'
            f'<p>{html.escape(sub or p["ciri"])}</p></div>')


def kotak_yakin(prob: float) -> None:
    kata, ket = keyakinan_kata(prob)
    st.html(f'<div class="yk"><div class="bul" style="--p:{prob * 100:.0f}%"><span>{prob * 100:.0f}%</span></div>'
            f'<div><b>Sistem {kata.lower()}</b><small>{html.escape(ket)}</small></div></div>')


def kartu_paket(kelas: str) -> None:
    p = PAKET[kelas]
    st.html(f'<div class="pkt"><div class="atas" style="background:{WARNA[kelas]}"><b>Paket {kelas}</b>'
            f'<span>{html.escape(p["judul"])}</span></div><div class="isi"><p><b>Ciri sepatu:</b> {html.escape(p["ciri"])}</p>'
            f'<p><b>Yang dikerjakan:</b> {html.escape(p["layanan"])}</p><small>Harga: {html.escape(harga(kelas))}</small></div></div>')


def daftar_tips(kelas: str) -> None:
    st.html('<ul class="tips">' + "".join(f"<li>{html.escape(t)}</li>" for t in PAKET[kelas]["tips"]) + "</ul>")


def foto_contoh(kelas: str) -> bytes | None:
    f = CONTOH_DIR / PAKET[kelas]["foto"]
    return f.read_bytes() if f.exists() else None


# ---------------------------------------------------------------- prediksi dengan model terbaik (pengguna tidak memilih model)
def model_dipakai():
    return L.model_terbaik()


def nilai_sepatu(data: bytes) -> tuple[str, float, list[float]]:
    info, eksp = model_dipakai()
    k, prob = L.prediksi(info.kunci, eksp, data)
    return KELAS[k], float(prob.max()), [float(x) for x in prob]


def peta(data: bytes):
    info, eksp = model_dipakai()
    return L.peta_perhatian(info.kunci, eksp, data)


# ---------------------------------------------------------------- daftar sepatu yang akan dicuci (disimpan selama sesi)
def daftar() -> list[dict]:
    return st.session_state.setdefault("pesanan", [])


def tambah(nama: str, data: bytes, kelas: str, yakin: float) -> bool:
    kunci = L.sidik(data)
    if any(x["id"] == kunci for x in daftar()):
        return False
    daftar().append(dict(id=kunci, nama=nama, foto=L.siapkan_citra(data)[0], kelas=kelas, yakin=yakin,
                         cek=yakin < AMBANG, waktu=datetime.now(T.WIB).strftime("%H.%M")))
    return True


def nama_tampil(nama: str) -> str:
    return Path(nama).stem.replace("_", " ")
