"""Isi dan tampilan dashboard pengguna (pelanggan Republik Bersih).

Model diambil dari folder ../dashboard (inti/), tampilan dibuat sendiri di sini:
maskot sepatu "Si Kiki", kotak bergaya stiker, dan nota bergaya struk.
"""
from __future__ import annotations

import base64
import html
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

import streamlit as st

from inti import layanan as L
from inti.model import HASIL_DIR, KELAS
from inti.tampilan import WIB, tanggal_id

CONTOH_DIR = HASIL_DIR.parent / "contoh_data" / "single_test"
ASET = Path(__file__).resolve().parent.parent / "aset"
AMBANG = 0.70      # di bawah ini hasil ditandai "dipastikan petugas"

# Harga paket Republik Bersih: Easy paling murah, setiap level lebih sulit tambah Rp10.000
PAKET = {
    "Easy": dict(
        judul="Kotor ringan", harga=35_000, mood="senang", warna="#3F8F5A", muda="#DDF1E2", foto="Easy_104.jpg",
        ciri="Sepatu masih cukup bersih, cuma berdebu atau ada noda kecil.",
        layanan="Cuci standar: bagian atas, sol, dan tali dibersihkan lalu dikeringkan.",
        kata="Sepatumu cuma kotor dikit kok! Dicuci standar juga sudah kinclong lagi.",
        tips=["Lap pakai kain lembap setiap habis dipakai.", "Simpan di tempat kering, jangan kena matahari langsung.",
              "Cuci rutin sebelum nodanya keburu menempel lama."]),
    "Medium": dict(
        judul="Kotor sedang", harga=45_000, mood="lumayan", warna="#C98A12", muda="#FBEBC6", foto="Medium_081.jpg",
        ciri="Ada lumpur atau noda di beberapa bagian sepatu.",
        layanan="Cuci lebih teliti: noda dan lumpur disikat per bagian, sampai sela-sela sol.",
        kata="Wah, ada lumpur dan noda di beberapa bagian nih. Perlu disikat lebih teliti.",
        tips=["Bersihkan lumpur selagi masih basah, jangan tunggu kering.", "Jangan dijemur di bawah matahari terik.",
              "Bawa ke laundry secepatnya biar noda tidak meresap."]),
    "Hard": dict(
        judul="Kotor berat", harga=55_000, mood="kotor", warna="#B3263A", muda="#F8D7DB", foto="Hard_083.jpg",
        ciri="Lumpur atau noda menutupi sebagian besar sepatu, atau warnanya sudah kusam.",
        layanan="Perawatan intensif: dibersihkan menyeluruh dan berulang pada noda yang membandel.",
        kata="Aduh, sepatumu habis petualangan berat ya! Butuh perawatan ekstra biar segar lagi.",
        tips=["Jangan digosok sikat keras di rumah, bahannya bisa rusak.", "Keringkan dengan diangin-anginkan.",
              "Ceritakan jenis nodanya (lumpur, oli, cat) ke petugas."]),
}


def rupiah(x: int) -> str:
    return "Rp" + f"{x:,}".replace(",", ".")


def harga(kelas: str) -> str:
    return rupiah(PAKET[kelas]["harga"])


def keyakinan_kata(p: float) -> tuple[str, str]:
    """Probabilitas -> (kata Si Kiki, penjelasan) dalam bahasa sehari-hari."""
    if p >= 0.85:
        return "Aku yakin banget", "Ciri sepatumu jelas cocok dengan level ini."
    if p >= AMBANG:
        return "Aku cukup yakin", "Sebagian besar ciri sepatumu cocok dengan level ini."
    return "Hmm, aku agak ragu", "Sepatumu mirip dua level sekaligus. Nanti kakak petugas yang memastikan, ya."


# ---------------------------------------------------------------- maskot Si Kiki (sepatu bermuka)
GARIS = "#3B1A1F"


def maskot(mood: str = "halo", lebar: int = 220) -> str:
    """SVG maskot. mood: halo | senang | lumayan | kotor | mikir."""
    mata = {
        "halo": f'<circle cx="78" cy="74" r="7" fill="{GARIS}"/><circle cx="106" cy="76" r="7" fill="{GARIS}"/>'
                '<circle cx="80.5" cy="71.5" r="2.4" fill="#fff"/><circle cx="108.5" cy="73.5" r="2.4" fill="#fff"/>',
        "senang": f'<path d="M70 75q8-10 16 0M98 77q8-10 16 0" fill="none" stroke="{GARIS}" stroke-width="5" stroke-linecap="round"/>',
        "lumayan": f'<circle cx="78" cy="75" r="6.5" fill="{GARIS}"/><circle cx="106" cy="77" r="6.5" fill="{GARIS}"/>'
                   '<circle cx="80" cy="73" r="2.2" fill="#fff"/><circle cx="108" cy="75" r="2.2" fill="#fff"/>',
        "kotor": f'<path d="M72 69l12 12M84 69l-12 12M100 71l12 12M112 71l-12 12" stroke="{GARIS}" stroke-width="4.5" stroke-linecap="round"/>',
        "mikir": f'<circle cx="80" cy="72" r="6.5" fill="{GARIS}"/><circle cx="108" cy="74" r="6.5" fill="{GARIS}"/>'
                 '<circle cx="82" cy="70" r="2.2" fill="#fff"/><circle cx="110" cy="72" r="2.2" fill="#fff"/>',
    }[mood]
    mulut = {
        "halo": f'<path d="M84 88q9 9 18 1" fill="none" stroke="{GARIS}" stroke-width="4.5" stroke-linecap="round"/>',
        "senang": f'<path d="M82 86q11 14 22 1z" fill="{GARIS}"/><path d="M87 92q6 4 12 0" fill="#F47C8A"/>',
        "lumayan": f'<path d="M85 91h16" stroke="{GARIS}" stroke-width="4.5" stroke-linecap="round"/>',
        "kotor": f'<path d="M80 93q5-6 10 0t10 0t8 0" fill="none" stroke="{GARIS}" stroke-width="4.5" stroke-linecap="round"/>',
        "mikir": f'<path d="M86 90q6-4 12 0" fill="none" stroke="{GARIS}" stroke-width="4.5" stroke-linecap="round"/>',
    }[mood]
    lumpur = ""
    if mood in ("lumayan", "kotor"):
        lumpur = ('<ellipse cx="146" cy="88" rx="11" ry="7" fill="#7A5230"/><ellipse cx="44" cy="96" rx="8" ry="5" fill="#7A5230"/>'
                  '<ellipse cx="160" cy="118" rx="12" ry="5" fill="#7A5230"/>')
    if mood == "kotor":
        lumpur += ('<ellipse cx="120" cy="60" rx="9" ry="6" fill="#7A5230"/><ellipse cx="62" cy="52" rx="7" ry="5" fill="#7A5230"/>'
                   '<ellipse cx="70" cy="118" rx="16" ry="6" fill="#7A5230"/><ellipse cx="112" cy="104" rx="10" ry="6" fill="#7A5230"/>'
                   f'<path d="M150 20q-6 8 0 14t0 14M166 26q-6 8 0 14t0 14" fill="none" stroke="#9C8E7A" stroke-width="4" stroke-linecap="round"/>')
    hiasan = {
        "halo": '<circle cx="176" cy="34" r="9" fill="#CFE6F5" stroke="#3B1A1F" stroke-width="3"/><circle cx="190" cy="58" r="5" fill="#CFE6F5" stroke="#3B1A1F" stroke-width="3"/>'
                '<circle cx="24" cy="44" r="6" fill="#CFE6F5" stroke="#3B1A1F" stroke-width="3"/>',
        "senang": '<path d="M172 22l4 10 10 4-10 4-4 10-4-10-10-4 10-4z" fill="#F2B544" stroke="#3B1A1F" stroke-width="2.5" stroke-linejoin="round"/>'
                  '<path d="M26 30l3 7 7 3-7 3-3 7-3-7-7-3 7-3z" fill="#F2B544" stroke="#3B1A1F" stroke-width="2.5" stroke-linejoin="round"/>'
                  '<path d="M186 70l2 5 5 2-5 2-2 5-2-5-5-2 5-2z" fill="#F2B544" stroke="#3B1A1F" stroke-width="2" stroke-linejoin="round"/>',
        "lumayan": '<path d="M132 40q-7 10 0 14 7-4 0-14z" fill="#8FD0F0" stroke="#3B1A1F" stroke-width="2.5"/>',
        "kotor": "",
        "mikir": '<circle cx="160" cy="40" r="4" fill="#fff" stroke="#3B1A1F" stroke-width="2.5"/><circle cx="172" cy="28" r="6" fill="#fff" stroke="#3B1A1F" stroke-width="2.5"/>'
                 '<text x="178" y="20" font-family="Arial Rounded MT Bold, Arial, sans-serif" font-weight="700" font-size="20" fill="#3B1A1F">?</text>',
    }[mood]
    svg = f"""<svg width="{lebar}" height="{round(lebar * .75)}" viewBox="0 0 200 150" xmlns="http://www.w3.org/2000/svg">
<ellipse cx="100" cy="140" rx="82" ry="7" fill="#3B1A1F" opacity=".12"/>
<path d="M22 112C16 76 30 42 62 36l28-3c8 15 22 24 40 28 30 7 52 20 54 51z" fill="#7A1C2B" stroke="{GARIS}" stroke-width="5" stroke-linejoin="round"/>
<path d="M138 63c26 6 44 18 46 49h-44c0-24-2-38-2-49z" fill="#F7EFE6" stroke="{GARIS}" stroke-width="5" stroke-linejoin="round"/>
<path d="M98 44l14-6M106 52l15-6M116 58l14-5" stroke="#F7EFE6" stroke-width="4.5" stroke-linecap="round"/>
<path d="M30 58c10 2 18 0 26-6" fill="none" stroke="#F2B544" stroke-width="5" stroke-linecap="round"/>
<rect x="12" y="110" width="178" height="22" rx="11" fill="#FFFFFF" stroke="{GARIS}" stroke-width="5"/>
<path d="M30 121h22M64 121h22M98 121h22M132 121h22" stroke="#E5D6CC" stroke-width="4" stroke-linecap="round"/>
<ellipse cx="66" cy="88" rx="8" ry="5" fill="#F47C8A" opacity=".75"/><ellipse cx="120" cy="91" rx="8" ry="5" fill="#F47C8A" opacity=".75"/>
{mata}{mulut}{lumpur}{hiasan}</svg>"""
    uri = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
    return f'<img class="maskot" src="{uri}" width="{lebar}" alt="Maskot Si Kiki">'


# ---------------------------------------------------------------- CSS
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Patrick+Hand&family=Nunito:wght@400;600;700;800&display=swap');
:root { --mr: #7A1C2B; --gl: #3B1A1F; --krem: #FFF7EE; --kertas: #FFFDF9; --kuning: #F2B544; --pink: #F9DCDC; }
[data-testid="stMainBlockContainer"], .block-container { padding-top: 2.2rem !important; padding-bottom: 4rem; max-width: 1240px; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMain"] { background-color: var(--krem);
  background-image: radial-gradient(#EBD3C8 1.3px, transparent 1.4px); background-size: 22px 22px; }
[data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label, [data-testid="stMain"] input,
[data-testid="stMain"] button, [data-testid="stMain"] summary { font-family: 'Nunito', Arial, sans-serif !important; }
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3, [data-testid="stMain"] h4 { font-family: 'Baloo 2', 'Nunito', sans-serif !important; color: var(--gl); }

/* ---------- sidebar: marun berbintik ---------- */
[data-testid="stSidebar"] > div:first-child { background-color: #6B1826;
  background-image: radial-gradient(rgba(255,255,255,.09) 1.6px, transparent 1.7px); background-size: 18px 18px; }
[data-testid="stSidebarHeader"] { padding: 1.3rem 1rem 1rem !important; height: auto !important; }
[data-testid="stSidebarHeader"] img { height: 58px; max-width: 250px; }
[data-testid="stSidebarNav"] a { border-radius: 30px; margin: 3px 8px; padding: .5rem 1rem; }
[data-testid="stSidebarNav"] a span { font-weight: 700; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #FFF7EE; box-shadow: 3px 3px 0 #F2B544; }
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #7A1C2B !important; }
[data-testid="stSidebarNav"] a:hover:not([aria-current="page"]) { background: rgba(255,255,255,.12); }
[data-testid="stNavSectionHeader"] { color: #F2B544 !important; font-family: 'Baloo 2', sans-serif !important; letter-spacing: .08em; font-size: .8rem; }

/* ---------- kotak stiker: garis tebal + bayangan keras ---------- */
[class*="st-key-kartu"] { background: var(--kertas); border: 2.5px solid var(--gl) !important; border-radius: 20px !important;
  box-shadow: 5px 5px 0 var(--gl); }
[class*="st-key-kartu_pink"] { background: #FDEBEA; }
[class*="st-key-kartu_kuning"] { background: #FFF3D6; }
[data-testid="stMain"] [data-testid="stExpander"] details { background: var(--kertas); border: 2.5px solid var(--gl) !important;
  border-radius: 16px; box-shadow: 4px 4px 0 var(--gl); }
[data-testid="stMain"] [data-testid="stExpander"] summary p { font-weight: 800; }

/* tombol: seperti tombol mainan */
[data-testid="stMain"] button[kind="primary"], [data-testid="stMain"] [data-testid="stDownloadButton"] button[kind="primary"] {
  border: 2.5px solid var(--gl) !important; border-radius: 30px !important; box-shadow: 3px 3px 0 var(--gl); font-weight: 800; transition: transform .08s, box-shadow .08s; }
[data-testid="stMain"] button[kind="primary"]:hover { transform: translate(-1px, -1px); box-shadow: 4px 4px 0 var(--gl); }
[data-testid="stMain"] button[kind="primary"]:active { transform: translate(3px, 3px); box-shadow: 0 0 0 var(--gl); }
[data-testid="stMain"] button[kind="secondary"] { border: 2px solid var(--gl) !important; border-radius: 30px !important; font-weight: 700; }
[data-testid="stMain"] [data-testid="stPageLink"] a { background: #FFFFFF; border: 2.5px solid var(--gl); border-radius: 30px; padding: .35rem 1rem;
  box-shadow: 3px 3px 0 var(--gl); }
[data-testid="stMain"] [data-testid="stPageLink"] a:hover { background: #FFF3D6; }
[data-testid="stMain"] [data-testid="stPageLink"] a span { font-weight: 800; color: var(--gl); }
[data-testid="stMain"] [data-testid="stFileUploaderDropzone"] { border: 2.5px dashed var(--mr); border-radius: 16px; background: #FFF9F2; }

/* ---------- judul halaman ---------- */
.jdl { display: flex; align-items: center; gap: 1rem; margin-bottom: .6rem; }
.jdl h1 { font-family: 'Baloo 2', sans-serif !important; font-size: 2.3rem !important; font-weight: 700 !important; color: var(--gl) !important;
  margin: 0 !important; padding: 0 !important; line-height: 1.1 !important; }
.jdl h1 span { background: linear-gradient(transparent 62%, #F2B544 62%, #F2B544 90%, transparent 90%); }
.jdl p { margin: .35rem 0 0; color: #6B5B57; font-size: 1.02rem; }
.jdl .ikon { flex: none; width: 64px; height: 64px; border-radius: 18px; background: #FFFFFF; border: 2.5px solid var(--gl);
  box-shadow: 4px 4px 0 var(--gl); display: flex; align-items: center; justify-content: center; font-size: 2rem; transform: rotate(-6deg); }

/* ---------- sambutan beranda ---------- */
.sambut { position: relative; background: #FFFFFF; border: 2.5px solid var(--gl); border-radius: 28px; box-shadow: 7px 7px 0 var(--gl);
  padding: 2.2rem 2.4rem; display: grid; grid-template-columns: 1.25fr 1fr; gap: 1.5rem; align-items: center; overflow: hidden; }
.sambut::before { content: ""; position: absolute; right: -80px; top: -90px; width: 420px; height: 420px; border-radius: 50%; background: #FDE3E1; }
.sambut::after { content: ""; position: absolute; right: 180px; bottom: -70px; width: 160px; height: 160px; border-radius: 50%; background: #FFF0C9; }
.sambut > * { position: relative; z-index: 1; }
.sambut .tag { display: inline-block; background: var(--kuning); border: 2px solid var(--gl); border-radius: 30px; padding: .25rem .9rem;
  font-family: 'Baloo 2', sans-serif; font-weight: 600; color: var(--gl); transform: rotate(-2deg); }
.sambut h2 { font-family: 'Baloo 2', sans-serif !important; font-size: 2.7rem !important; line-height: 1.22 !important; color: var(--gl) !important;
  margin: .9rem 0 .7rem !important; padding: 0 !important; font-weight: 700 !important; }
.sambut h2 em { font-style: normal; color: var(--mr); position: relative; white-space: nowrap; }
.sambut h2 em::after { content: ""; position: absolute; left: 0; right: 0; bottom: -4px; height: 10px;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='40' height='10'%3E%3Cpath d='M0 6q10-8 20 0t20 0' fill='none' stroke='%23F2B544' stroke-width='4'/%3E%3C/svg%3E") repeat-x; }
.sambut p { font-family: 'Nunito', sans-serif; font-size: 1.08rem; color: #4E3F3B; line-height: 1.6; margin: 0; }
.sambut .kanan { text-align: center; }
.gelembung { position: relative; display: inline-block; background: #FFFFFF; border: 2.5px solid var(--gl); border-radius: 22px;
  padding: .8rem 1.1rem; font-family: 'Nunito', sans-serif; font-weight: 700; color: var(--gl); font-size: 1rem; line-height: 1.4; max-width: 300px; text-align: left; }
.gelembung::after { content: ""; position: absolute; left: 50%; bottom: -14px; width: 22px; height: 22px; background: inherit;
  border-right: 2.5px solid var(--gl); border-bottom: 2.5px solid var(--gl); transform: translateX(-50%) rotate(45deg); }
.gelembung.kiri::after { left: -13px; top: 50%; bottom: auto; transform: translateY(-50%) rotate(135deg); }
.maskot { display: block; margin: 1.2rem auto 0; max-width: 100%; height: auto; }
.harga-mini { display: flex; gap: .6rem; flex-wrap: wrap; margin-top: 1.3rem; }
.harga-mini span { border: 2px solid var(--gl); border-radius: 14px; padding: .4rem .8rem; font-family: 'Nunito', sans-serif; font-weight: 800; font-size: .92rem; color: var(--gl); }
@media (max-width: 1000px) { .sambut { grid-template-columns: 1fr; } .sambut h2 { font-size: 2rem !important; } }

/* ---------- langkah ---------- */
.lkh { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 18px; }
.lkh > div { background: #FFFFFF; border: 2.5px solid var(--gl); border-radius: 20px; padding: 1.1rem 1.2rem 1.2rem; box-shadow: 4px 4px 0 var(--gl); }
.lkh > div:nth-child(odd) { transform: rotate(-1deg); } .lkh > div:nth-child(even) { transform: rotate(1deg); }
.lkh .e { font-size: 2rem; line-height: 1; }
.lkh .n { display: inline-block; margin-left: .4rem; background: var(--kuning); border: 2px solid var(--gl); border-radius: 50%;
  width: 30px; height: 30px; text-align: center; line-height: 26px; font-family: 'Baloo 2', sans-serif; font-weight: 700; color: var(--gl); vertical-align: top; }
.lkh b { display: block; margin: .7rem 0 .25rem; font-family: 'Baloo 2', sans-serif; font-size: 1.15rem; color: var(--gl); font-weight: 600; }
.lkh span { font-family: 'Nunito', sans-serif; font-size: .92rem; color: #5E4E4A; line-height: 1.5; }

/* ---------- kartu paket ---------- */
.pkt { background: #FFFFFF; border: 2.5px solid var(--gl); border-radius: 22px; box-shadow: 5px 5px 0 var(--gl); overflow: hidden; height: 100%; font-family: 'Nunito', sans-serif; }
.pkt .atas { padding: .9rem 1.1rem .85rem; border-bottom: 2.5px solid var(--gl); display: flex; flex-direction: column; align-items: flex-start; gap: .55rem; }
.pkt .atas small { font-weight: 800; font-size: .78rem; letter-spacing: .08em; text-transform: uppercase; color: var(--gl); opacity: .75; }
.pkt .atas b { display: block; font-family: 'Baloo 2', sans-serif; font-size: 1.7rem; color: var(--gl); line-height: 1.1; }
.pkt .label-harga { flex: none; white-space: nowrap; background: #FFFFFF; border: 2.5px solid var(--gl); border-radius: 12px;
  padding: .3rem .7rem; font-family: 'Baloo 2', sans-serif; font-weight: 700; font-size: 1.15rem; color: var(--mr); transform: rotate(4deg); box-shadow: 2px 2px 0 var(--gl); }
.pkt .isi { padding: 1rem 1.2rem 1.2rem; font-size: .95rem; color: #3B2C29; line-height: 1.55; }
.pkt .isi p { margin: 0 0 .6rem; }

/* ---------- hasil ---------- */
.hasil-k { display: grid; grid-template-columns: 210px 1fr; gap: 1.2rem; align-items: center; border: 2.5px solid var(--gl); border-radius: 24px;
  padding: 1.2rem 1.4rem; box-shadow: 5px 5px 0 var(--gl); font-family: 'Nunito', sans-serif; }
.hasil-k .maskot { margin: 0; }
.hasil-k .lv { font-family: 'Baloo 2', sans-serif; font-size: 3rem; font-weight: 700; line-height: 1; color: var(--gl); }
.hasil-k .lv small { font-size: 1.1rem; font-weight: 600; margin-left: .4rem; }
.hasil-k .tt { font-weight: 800; font-size: .8rem; letter-spacing: .08em; text-transform: uppercase; color: var(--gl); opacity: .7; }
.hasil-k .gelembung { margin-top: .8rem; max-width: none; font-weight: 600; }
.hasil-k .stiker { display: inline-block; margin-top: 1rem; background: #FFFFFF; border: 2.5px solid var(--gl); border-radius: 14px; padding: .35rem .9rem;
  font-family: 'Baloo 2', sans-serif; font-weight: 700; font-size: 1.3rem; color: var(--mr); transform: rotate(-3deg); box-shadow: 3px 3px 0 var(--gl); white-space: nowrap; }
@media (max-width: 900px) { .hasil-k { grid-template-columns: 1fr; } }
.yakin { display: flex; align-items: center; gap: 1rem; font-family: 'Nunito', sans-serif; }
.yakin .titik { display: flex; gap: 5px; }
.yakin .titik i { width: 18px; height: 18px; border-radius: 50%; border: 2px solid var(--gl); background: #FFFFFF; }
.yakin .titik i.on { background: var(--mr); }
.yakin b { font-size: 1.05rem; color: var(--gl); }
.yakin small { display: block; color: #6B5B57; font-size: .9rem; }
.tips { margin: .3rem 0 0; padding: 0; list-style: none; font-family: 'Nunito', sans-serif; }
.tips li { position: relative; padding-left: 1.9rem; margin-bottom: .6rem; font-size: .96rem; color: #3B2C29; }
.tips li::before { content: "✓"; position: absolute; left: 0; top: -1px; width: 22px; height: 22px; border-radius: 50%; background: var(--kuning);
  border: 2px solid var(--gl); font-size: .75rem; font-weight: 800; text-align: center; line-height: 18px; color: var(--gl); }

/* ---------- ringkasan cek banyak ---------- */
.chip-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 14px; }
.chip-grid > div { border: 2.5px solid var(--gl); border-radius: 18px; padding: .9rem 1.1rem; box-shadow: 4px 4px 0 var(--gl); font-family: 'Nunito', sans-serif; }
.chip-grid b { display: block; font-family: 'Baloo 2', sans-serif; font-size: 2.2rem; line-height: 1.05; color: var(--gl); }
.chip-grid span { font-weight: 700; font-size: .92rem; color: #3B2C29; }
.lbl-lv { display: inline-block; border: 2px solid var(--gl); border-radius: 20px; padding: .1rem .7rem; font-family: 'Baloo 2', sans-serif; font-weight: 600;
  font-size: .95rem; color: var(--gl); }

/* ---------- struk ---------- */
.struk { position: relative; background: #FFFFFF; padding: 1.4rem 1.4rem 1.6rem; font-family: 'Courier New', Courier, monospace; color: #2B2B2B;
  border-left: 2.5px solid var(--gl); border-right: 2.5px solid var(--gl); filter: drop-shadow(5px 5px 0 var(--gl)); margin: 14px 0; }
.struk::before, .struk::after { content: ""; position: absolute; left: -2.5px; right: -2.5px; height: 14px;
  background: linear-gradient(135deg, var(--gl) 25%, transparent 25%) 0 0/16px 14px, linear-gradient(225deg, var(--gl) 25%, transparent 25%) 0 0/16px 14px; }
.struk::before { top: -14px; transform: scaleY(-1); }
.struk::after { bottom: -14px; }
.struk .kop { text-align: center; border-bottom: 2px dashed #9A8F8C; padding-bottom: .7rem; margin-bottom: .6rem; }
.struk .kop b { display: block; font-size: 1.15rem; letter-spacing: .1em; }
.struk .kop small { font-size: .8rem; color: #5E5E5E; }
.struk .br { display: flex; justify-content: space-between; gap: .6rem; font-size: .9rem; padding: .22rem 0; }
.struk .br span:first-child { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.struk .tot { border-top: 2px dashed #9A8F8C; margin-top: .5rem; padding-top: .6rem; font-weight: 700; font-size: 1.05rem; }
.struk .kaki { text-align: center; font-size: .78rem; color: #5E5E5E; margin-top: .8rem; }
.catat { font-family: 'Nunito', sans-serif; font-size: .98rem; color: #3B2C29; line-height: 1.6; }

/* ================= ukuran tulisan diperbesar (lebih mudah dibaca) ================= */
html { font-size: 16px; }
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p, [data-testid="stMain"] [data-testid="stMarkdownContainer"] li { font-size: 1.05rem; line-height: 1.6; }
[data-testid="stMain"] [data-testid="stCaptionContainer"], [data-testid="stMain"] [data-testid="stCaptionContainer"] p { font-size: .95rem !important; }
[data-testid="stMain"] label p, [data-testid="stMain"] [data-testid="stWidgetLabel"] p { font-size: 1rem !important; font-weight: 700; }
[data-testid="stMain"] button p, [data-testid="stMain"] [data-testid="stPageLink"] a span { font-size: 1rem !important; }
[data-testid="stMain"] [data-testid="stExpander"] summary p { font-size: 1.05rem !important; }
[data-testid="stMain"] h3 { font-size: 1.75rem !important; }
[data-testid="stMain"] h4 { font-size: 1.35rem !important; }
.jdl h1 { font-size: 2.5rem !important; }
.jdl p { font-size: 1.1rem; margin-top: .9rem !important; background: rgba(255,247,238,.85); display: inline-block; padding: .1rem .5rem; border-radius: 8px; }
.jdl .ikon { width: 68px; height: 68px; font-size: 2.1rem; }
.sambut h2 { font-size: 2.8rem !important; }
.sambut p { font-size: 1.12rem; }
.sambut .tag { font-size: .98rem; }
.harga-mini span { font-size: .98rem; padding: .45rem .85rem; }
.gelembung { font-size: 1.05rem; max-width: 320px; }
.lkh b { font-size: 1.22rem; }
.lkh span { font-size: .98rem; }
.lkh .e { font-size: 2.1rem; }
.pkt .atas b { font-size: 1.6rem; }
.pkt .atas small { font-size: .8rem; }
.pkt .label-harga { font-size: 1.05rem; }
.pkt .isi { font-size: 1rem; }
.hasil-k .lv { font-size: 3.1rem; }
.hasil-k .lv small { font-size: 1.15rem; }
.hasil-k .tt { font-size: .9rem; }
.hasil-k .stiker { font-size: 1.25rem; }
.yakin b { font-size: 1.1rem; }
.yakin small { font-size: .95rem; }
.yakin .titik i { width: 18px; height: 18px; }
.tips li { font-size: 1.02rem; margin-bottom: .65rem; }
.chip-grid b { font-size: 2.2rem; }
.chip-grid span { font-size: .98rem; }
.lbl-lv { font-size: .98rem; }
.struk .br { font-size: .96rem; }
.struk .kop b { font-size: 1.2rem; }
.struk .tot { font-size: 1.08rem; }
.struk .kaki { font-size: .88rem; }
.catat { font-size: 1.03rem; }
.catat small { font-size: .98rem; }

/* ================= menu sidebar: sudah berwarna sebelum dipilih, berubah saat dipilih ================= */
[data-testid="stSidebarNav"] a { background: #8F2A3C; border: 2px solid rgba(242,181,68,.55); border-radius: 30px;
  margin: 6px 10px; padding: .6rem 1.05rem; box-shadow: 3px 3px 0 #3B0C15; transition: background .12s, transform .08s; }
[data-testid="stSidebarNav"] a span { font-size: 1.02rem !important; font-weight: 800; color: #FFF7EE !important; }
[data-testid="stSidebarNav"] a [data-testid="stIconMaterial"] { color: #F2B544 !important; }
[data-testid="stSidebarNav"] a:hover:not([aria-current="page"]) { background: #A8384B; transform: translate(-1px, -1px); }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #FFF7EE; border-color: #F2B544; box-shadow: 3px 3px 0 #F2B544; }
[data-testid="stSidebarNav"] a[aria-current="page"] span, [data-testid="stSidebarNav"] a[aria-current="page"] [data-testid="stIconMaterial"] { color: #7A1C2B !important; }
[data-testid="stNavSectionHeader"] { font-size: .95rem !important; margin-top: .6rem; }
section[data-testid="stSidebar"][aria-expanded="true"] { width: 350px !important; min-width: 350px !important; }
[data-testid="stSidebarNav"] a span { white-space: nowrap; overflow: visible; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { font-size: 1.08rem; }
</style>
"""


# ---------------------------------------------------------------- lapisan "lucu": konfeti, warna-warni, goyang, tulisan tangan
_KONFETI = ('<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">'
            '<circle cx="20" cy="30" r="5" fill="#F9B4C4"/><circle cx="150" cy="18" r="4" fill="#9FD3F5"/>'
            '<circle cx="210" cy="120" r="6" fill="#B9E3B0"/><circle cx="90" cy="200" r="5" fill="#FFD66B"/>'
            '<circle cx="60" cy="110" r="3" fill="#D7B8F5"/><circle cx="185" cy="215" r="3.5" fill="#F9B4C4"/>'
            '<path d="M110 80l3 7 7 3-7 3-3 7-3-7-7-3 7-3z" fill="#FFD66B"/>'
            '<path d="M200 50l2 5 5 2-5 2-2 5-2-5-5-2 5-2z" fill="#F9B4C4"/>'
            '<path d="M20 170q8-8 16 0t16 0" fill="none" stroke="#9FD3F5" stroke-width="3" stroke-linecap="round"/>'
            '<path d="M140 150q8-8 16 0t16 0" fill="none" stroke="#B9E3B0" stroke-width="3" stroke-linecap="round"/>'
            '<circle cx="230" cy="180" r="7" fill="none" stroke="#9FD3F5" stroke-width="2.5"/>'
            '<circle cx="40" cy="70" r="6" fill="none" stroke="#F9B4C4" stroke-width="2.5"/>'
            '<rect x="95" y="135" width="9" height="9" rx="2" transform="rotate(25 99 139)" fill="#D7B8F5"/></svg>')
KONFETI = "data:image/svg+xml," + quote(_KONFETI, safe="")

CSS_LUCU = """
<style>
/* latar krem dengan konfeti warna-warni */
[data-testid="stMain"] { background-color: #FFF7EE !important; background-image: url("KONFETI") !important; background-size: 240px 240px !important; }

/* font: Baloo 2 gemuk untuk judul, tulisan tangan untuk ucapan Si Kiki */
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3, [data-testid="stMain"] h4 { font-family: 'Baloo 2', sans-serif !important; font-weight: 800 !important; letter-spacing: .01em; }
[data-testid="stMain"] h3 { position: relative; display: inline-block; padding-bottom: .5rem !important; }
[data-testid="stMain"] h3::after { content: ""; position: absolute; left: 0; bottom: 0; width: 100%; max-width: 260px; height: 12px;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='12'%3E%3Cpath d='M2 7q10-9 20 0t20 0' fill='none' stroke='%23F47C8A' stroke-width='4' stroke-linecap='round'/%3E%3C/svg%3E") repeat-x; }
.gelembung, .hasil-k .gelembung { font-family: 'Patrick Hand', 'Comic Sans MS', cursive !important; font-size: 1.32rem !important; font-weight: 400 !important; line-height: 1.3 !important; }
.jdl h1 span { background: none; color: #7A1C2B; position: relative; }
.jdl h1 span::after { content: ""; position: absolute; left: 0; right: 0; bottom: -6px; height: 12px;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='40' height='12'%3E%3Cpath d='M0 7q10-9 20 0t20 0' fill='none' stroke='%23F2B544' stroke-width='5'/%3E%3C/svg%3E") repeat-x; }

/* animasi */
@keyframes melayang { 0%, 100% { transform: translateY(0) rotate(-3deg); } 50% { transform: translateY(-10px) rotate(3deg); } }
@keyframes goyang { 0%, 100% { transform: rotate(-6deg); } 50% { transform: rotate(6deg); } }
@keyframes naik { 0% { transform: translateY(0) scale(.8); opacity: 0; } 15% { opacity: .9; } 100% { transform: translateY(-260px) scale(1.1); opacity: 0; } }
@keyframes kedip { 0%, 100% { transform: scale(1) rotate(0); } 50% { transform: scale(1.06) rotate(-2deg); } }
.sambut .maskot, .hasil-k .maskot { animation: melayang 3.2s ease-in-out infinite; }
.jdl .ikon { animation: goyang 2.6s ease-in-out infinite; }
.sambut .bbl { position: absolute; bottom: -20px; border-radius: 50%; border: 2.5px solid #3B1A1F; background: rgba(207,230,245,.75);
  animation: naik 6s linear infinite; z-index: 0; }
.sambut .b1 { right: 30%; width: 22px; height: 22px; animation-delay: 0s; }
.sambut .b2 { right: 18%; width: 14px; height: 14px; animation-delay: 1.4s; }
.sambut .b3 { right: 8%; width: 30px; height: 30px; animation-delay: 2.6s; }
.sambut .b4 { right: 40%; width: 12px; height: 12px; animation-delay: 3.8s; }
.sambut .b5 { right: 24%; width: 18px; height: 18px; animation-delay: 4.7s; }
.sambut .tag { animation: kedip 2.4s ease-in-out infinite; }
@media (prefers-reduced-motion: reduce) { .sambut .maskot, .hasil-k .maskot, .jdl .ikon, .sambut .bbl, .sambut .tag { animation: none; } }

/* bentuk "digambar tangan": sudut tidak rata */
.sambut { border-radius: 38px 18px 42px 20px / 20px 42px 18px 38px !important; }
.lkh > div, .chip-grid > div { border-radius: 26px 12px 28px 14px / 14px 28px 12px 26px !important; transition: transform .15s; }
.lkh > div:hover, .chip-grid > div:hover { transform: rotate(0) translateY(-4px) !important; }
.lkh > div:nth-child(1) { background: #FFE3EA; } .lkh > div:nth-child(2) { background: #E3F4DC; }
.lkh > div:nth-child(3) { background: #FFF1C4; } .lkh > div:nth-child(4) { background: #DDEEFC; }
.chip-grid > div:nth-child(odd) { transform: rotate(-1.5deg); } .chip-grid > div:nth-child(even) { transform: rotate(1.5deg); }
.pkt { border-radius: 26px 14px 28px 16px / 16px 28px 14px 26px !important; }
.hasil-k { border-radius: 32px 16px 34px 18px / 18px 34px 16px 32px !important; }
.lkh .n, .pkt .label-harga, .hasil-k .stiker { font-family: 'Baloo 2', sans-serif !important; font-weight: 800 !important; }
.lkh b, .chip-grid b, .hasil-k .lv, .pkt .atas b, .sambut h2, .jdl h1 { font-family: 'Baloo 2', sans-serif !important; font-weight: 800 !important; }

/* kotak stiker Streamlit: sudut tak rata, kartu level miring seperti ditempel, foto ber-selotip */
[class*="st-key-kartu"] { border-radius: 28px 14px 30px 16px / 16px 30px 14px 28px !important; position: relative; }
[class*="st-key-kartu_lvl"] { transition: transform .18s; }
.st-key-kartu_lvl_Easy { transform: rotate(-1.6deg); background: #EAF7E4 !important; }
.st-key-kartu_lvl_Medium { transform: rotate(1.2deg); background: #FFF4D2 !important; }
.st-key-kartu_lvl_Hard { transform: rotate(-1deg); background: #FDE6EA !important; }
[class*="st-key-kartu_lvl"]:hover { transform: rotate(0) translateY(-6px) scale(1.01); }
[class*="st-key-kartu_lvl"]::before, .st-key-kartu_foto::before, .st-key-kartu_pk_foto::before {
  content: ""; position: absolute; top: -12px; left: 50%; width: 92px; height: 26px; transform: translateX(-50%) rotate(-4deg); z-index: 5;
  background: repeating-linear-gradient(45deg, rgba(242,181,68,.85) 0 8px, rgba(255,225,150,.85) 8px 16px); border: 1.5px solid rgba(59,26,31,.35); }
[class*="st-key-kartu"] img { border: 2.5px solid #3B1A1F; border-radius: 16px; }
[class*="st-key-kartu_cb_"]:nth-of-type(odd) { transform: rotate(-1deg); }
[class*="st-key-kartu_cb_"]:hover { transform: rotate(0) translateY(-4px); }

/* tombol: bergoyang saat disentuh */
@keyframes gemetar { 0%, 100% { transform: rotate(0); } 25% { transform: rotate(-3deg); } 75% { transform: rotate(3deg); } }
[data-testid="stMain"] [data-testid="stPageLink"] a:hover, [data-testid="stMain"] button[kind="primary"]:hover { animation: gemetar .35s ease-in-out; }
[data-testid="stMain"] [data-testid="stPageLink"] a { background: #FFFFFF; }
[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stPageLink"]:nth-of-type(1) a { background: #FFE3EA; }

/* menu sidebar: tiap menu punya warna permen sendiri; yang dipilih jadi putih, miring, dan berbayang emas */
[data-testid="stSidebarNav"] a { background: #FFD6A5 !important; border: 2.5px solid #2A0A10 !important; box-shadow: 3px 3px 0 #2A0A10 !important;
  border-radius: 26px 14px 26px 14px / 14px 26px 14px 26px !important; transition: transform .12s; }
[data-testid="stSidebarNav"] a[href$="/cek_sepatu"] { background: #CDEAC0 !important; }
[data-testid="stSidebarNav"] a[href$="/cek_banyak"] { background: #BDE0FE !important; }
[data-testid="stSidebarNav"] a[href$="/pesanan"] { background: #FFC8DD !important; }
[data-testid="stSidebarNav"] a[href$="/paket"] { background: #FFF1A8 !important; }
[data-testid="stSidebarNav"] a[href$="/panduan"] { background: #E0C3FC !important; }
[data-testid="stSidebarNav"] a span, [data-testid="stSidebarNav"] a [data-testid="stIconMaterial"] { color: #2A0A10 !important; }
[data-testid="stSidebarNav"] a span:not([data-testid="stIconMaterial"]) { font-family: 'Baloo 2', sans-serif !important; font-size: 1.08rem !important; font-weight: 700 !important; }
[data-testid="stSidebarNav"] a:hover:not([aria-current="page"]) { transform: translateX(4px) rotate(-1deg); filter: brightness(1.04); }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #FFFFFF !important; border-color: #F2B544 !important;
  box-shadow: 4px 4px 0 #F2B544 !important; transform: rotate(-2deg) scale(1.04); }
[data-testid="stSidebarNav"] a[aria-current="page"] span, [data-testid="stSidebarNav"] a[aria-current="page"] [data-testid="stIconMaterial"] { color: #7A1C2B !important; }
[data-testid="stSidebarNav"] [data-testid="stIconMaterial"] { font-family: "Material Symbols Rounded" !important; }
[data-testid="stNavSectionHeader"] { font-family: 'Baloo 2', sans-serif !important; font-size: 1rem !important; }
</style>
""".replace("KONFETI", KONFETI)


def pasang_css() -> None:
    st.html(CSS + CSS_LUCU)


def judul(teks: str, sub: str, emoji: str) -> None:
    """Judul halaman. Kata di antara [[ ]] diberi stabilo kuning."""
    t = html.escape(teks).replace("[[", "<span>").replace("]]", "</span>")
    st.html(f'<div class="jdl"><div class="ikon">{emoji}</div><div><h1>{t}</h1><p>{html.escape(sub)}</p></div></div>')


def sambutan() -> None:
    harga_mini = "".join(f'<span style="background:{PAKET[k]["muda"]}">{k} · {harga(k)}</span>' for k in KELAS)
    st.html(f"""<div class="sambut"><i class="bbl b1"></i><i class="bbl b2"></i><i class="bbl b3"></i><i class="bbl b4"></i><i class="bbl b5"></i><div>
<span class="tag">Republik Bersih · Malang</span>
<h2>Sepatumu kotor <em>seberapa parah</em>? Foto aja dulu!</h2>
<p>Kirim foto sepatumu, nanti Si Kiki menebak level cucinya: Easy, Medium, atau Hard. Kamu langsung tahu paket dan
kisaran harganya sebelum datang ke outlet.</p>
<div class="harga-mini">{harga_mini}</div></div>
<div class="kanan"><div class="gelembung">Halo! Aku Si Kiki 👋<br>Aku bantu cek sepatumu, ya.</div>{maskot("halo", 270)}</div></div>""")


def langkah(daftar: list[tuple[str, str, str]]) -> None:
    isi = "".join(f'<div><span class="e">{e}</span><span class="n">{i}</span><b>{html.escape(j)}</b><span>{html.escape(k)}</span></div>'
                  for i, (e, j, k) in enumerate(daftar, 1))
    st.html(f'<div class="lkh">{isi}</div>')


def kartu_paket(kelas: str) -> None:
    p = PAKET[kelas]
    st.html(f'<div class="pkt"><div class="atas" style="background:{p["muda"]}"><div><small>{html.escape(p["judul"])}</small>'
            f'<b>Paket {kelas}</b></div><div class="label-harga">{harga(kelas)}</div></div>'
            f'<div class="isi"><p><b>Ciri sepatu:</b> {html.escape(p["ciri"])}</p><p><b>Yang dikerjakan:</b> {html.escape(p["layanan"])}</p></div></div>')


def kartu_hasil(kelas: str, ragu: bool = False) -> None:
    p = PAKET[kelas]
    kata = p["kata"] if not ragu else f"Kayaknya sih level {kelas}, tapi aku belum terlalu yakin. Nanti kakak petugas yang memastikan, ya."
    st.html(f'<div class="hasil-k" style="background:{p["muda"]}">{maskot("mikir" if ragu else p["mood"], 210)}'
            f'<div><div class="tt">Tebakan Si Kiki</div><div class="lv">{kelas}<small>{html.escape(p["judul"])}</small></div>'
            f'<div class="gelembung kiri">{html.escape(kata)}</div><div class="stiker">Paket {kelas} · {harga(kelas)}</div></div></div>')


def kotak_yakin(prob: float) -> None:
    kata, ket = keyakinan_kata(prob)
    on = round(prob * 10)
    titik = "".join(f'<i class="{"on" if i < on else ""}"></i>' for i in range(10))
    st.html(f'<div class="yakin"><div class="titik">{titik}</div><div><b>{html.escape(kata)} ({prob:.0%})</b>'
            f'<small>{html.escape(ket)}</small></div></div>')


def daftar_tips(kelas: str) -> None:
    st.html('<ul class="tips">' + "".join(f"<li>{html.escape(t)}</li>" for t in PAKET[kelas]["tips"]) + "</ul>")


def chip_ringkas(daftar: list[tuple[str, str, str]]) -> None:
    """daftar: (angka, keterangan, warna latar)."""
    st.html('<div class="chip-grid">' + "".join(f'<div style="background:{w}"><b>{html.escape(a)}</b><span>{html.escape(k)}</span></div>'
                                              for a, k, w in daftar) + "</div>")


def label_level(kelas: str) -> str:
    return f'<span class="lbl-lv" style="background:{PAKET[kelas]["muda"]}">{kelas} · {harga(kelas)}</span>'


def struk(baris: list[tuple[str, str]], total: str, nama: str = "") -> None:
    isi = "".join(f'<div class="br"><span>{html.escape(a)}</span><span>{html.escape(b)}</span></div>' for a, b in baris)
    st.html(f'<div class="struk"><div class="kop"><b>REPUBLIK BERSIH</b><small>Cuci sepatu · Malang<br>{tanggal_id()}'
            f'{"<br>a.n. " + html.escape(nama) if nama else ""}</small></div>{isi}'
            f'<div class="br tot"><span>PERKIRAAN TOTAL</span><span>{html.escape(total)}</span></div>'
            '<div class="kaki">* perkiraan dari foto, harga akhir<br>dipastikan petugas di outlet<br>~ terima kasih ~</div></div>')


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
                         cek=yakin < AMBANG, waktu=datetime.now(WIB).strftime("%H.%M")))
    return True


def total_harga(isi: list[dict]) -> int:
    return sum(PAKET[x["kelas"]]["harga"] for x in isi)


def nama_tampil(nama: str) -> str:
    return Path(nama).stem.replace("_", " ")
