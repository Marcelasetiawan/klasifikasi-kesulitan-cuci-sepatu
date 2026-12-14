"""Komponen tampilan bersama: CSS, header halaman, banner, kartu KPI, dan daftar batang.

Warna dan font utama diatur di .streamlit/config.toml. CSS di sini hanya untuk elemen yang tidak
tersedia secara bawaan di Streamlit (banner, kartu KPI berikon, daftar batang seperti contoh dashboard).
"""
from __future__ import annotations

import base64
import html
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

import streamlit as st

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]

# palet poster: marun sebagai warna utama, sisanya hanya untuk membedakan data (kelas / kelompok model)
MARUN, MARUN_GELAP, MARUN_MUDA = "#7A1C2B", "#5C1420", "#F2E6E8"
TEKS, ABU, GARIS = "#1F1F1F", "#5A5A5A", "#D9D2D0"

# nama warna lama tetap dipakai halaman, tetapi nilainya sudah palet poster
WARNA = {
    "ungu": MARUN, "biru": "#4A5568", "hijau": "#4E8A5B", "oranye": "#C9932B", "merah": "#B3263A",
    "kuning": "#C9932B", "pink": "#C0687A", "toska": "#2F7A78", "langit": "#4A6FA5",
}

# ikon garis sederhana (viewBox 24)
IKON = {
    "foto": '<rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.5-3.5a2 2 0 0 0-2.8 0L6 21"/>',
    "kilau": '<path d="M12 3l1.8 5.4L19 10l-5.2 1.6L12 17l-1.8-5.4L5 10l5.2-1.6z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
    "lapis": '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/>',
    "piala": '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "cek": '<path d="M20 6 9 17l-5-5"/>',
    "awas": '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    "daun": '<path d="M5 19c8 0 14-6 14-14-8 0-14 6-14 14z"/><path d="M5 19l7-7"/>',
    "tetes": '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
    "api": '<path d="M12 3c1 4 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3.5 2-4.5 0 2 1 3 2 3 0-3-1-5 1-8.5z"/>',
    "jam": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "orang": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "berkas": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>',
}


MATERIAL = {"foto": "photo_library", "kilau": "auto_awesome", "lapis": "layers", "piala": "trophy", "target": "my_location",
            "cek": "check", "awas": "error", "grid": "grid_view", "daun": "eco", "tetes": "water_drop", "api": "local_fire_department",
            "jam": "schedule", "orang": "storefront", "berkas": "description"}


def _svg(nama: str, ukuran: int = 20) -> str:
    """Ikon Material Symbols (font bawaan Streamlit)."""
    return f'<span class="msr" style="font-size:{ukuran + 2}px">{MATERIAL[nama]}</span>'


WIB = timezone(timedelta(hours=7))   # Malang memakai WIB (UTC+7); server deploy biasanya memakai UTC


def tanggal_id(d: date | None = None) -> str:
    d = d or datetime.now(WIB).date()
    return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month - 1]} {d.year}"


CSS = """
<style>
.msr { font-family: "Material Symbols Rounded"; font-weight: 400; font-style: normal; line-height: 1; letter-spacing: normal;
  text-transform: none; white-space: nowrap; direction: ltr; -webkit-font-smoothing: antialiased; font-feature-settings: "liga"; }
/* ---------- kerangka ---------- */
[data-testid="stMainBlockContainer"], .block-container { padding-top: 0 !important; padding-bottom: 3rem; max-width: 1320px; }
[data-testid="stHeader"] { background: transparent; pointer-events: none; }
[data-testid="stHeader"] button, [data-testid="stHeader"] a { pointer-events: auto; }
[data-testid="stElementContainer"]:has(.hdr) { position: sticky; top: 0; z-index: 990; }
[data-testid="stSidebarHeader"] { padding: 1.2rem 1.1rem 0.6rem; }
[data-testid="stSidebarHeader"] img { height: 54px; max-width: 250px; }
/* sidebar: marun gelap bergradasi dengan sorotan emas di bawah */
[data-testid="stSidebar"] > div:first-child { background: radial-gradient(120% 45% at 50% 108%, rgba(217,164,65,.28), transparent 60%),
  linear-gradient(180deg, #3E0B14 0%, #5C1420 55%, #6E1726 100%); }
[data-testid="stSidebarHeader"] { border-bottom: 1px solid rgba(240,200,115,.3); margin: 0 1rem .6rem; padding-left: 0 !important; padding-right: 0 !important; }
[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"], [data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div[class*="st-emotion"][style*="border"] { border-color: rgba(240,200,115,.35) !important; }
[data-testid="stSidebar"] strong { color: #F0C873; }
[data-testid="stSidebarNav"] a { border-radius: 10px; margin: 2px 6px; padding: 0.5rem 0.85rem; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #FFF6EE; }
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #7A1C2B !important; font-weight: 700; }
[data-testid="stSidebarNav"] a:hover:not([aria-current="page"]) { background: rgba(255, 255, 255, .10); }
[data-testid="stNavSectionHeader"] { color: #F0C873 !important; letter-spacing: .1em; font-size: .72rem; font-weight: 700; text-transform: uppercase; }

/* single test hanya menerima 1 foto: tombol "+" (yang sebenarnya mengganti foto) disembunyikan */
.st-key-st_unggah [data-testid="stBaseButton-borderlessIcon"] { display: none; }

/* ---------- kotak (container ber-key kartu_* / tint_*): putih, garis tipis, garis atas marun seperti poster ---------- */
[class*="st-key-kartu"], [class*="st-key-tint_"] { background: #F6E5E7; border: 1px solid #E5CBCF !important;
  border-radius: 14px !important; }

/* ---------- header halaman: pita marun seperti judul poster ---------- */
.hdr { display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap;
  background: #6A1624; padding: .95rem 0; margin-bottom: .6rem; border-bottom: 2px solid #C9932B;
  box-shadow: 0 0 0 100vmax #6A1624; clip-path: inset(0 -100vmax 0 -100vmax); }
.hdr > div:first-child { flex: 1 1 0; min-width: 260px; }
/* ruang kanan untuk tombol Fork / GitHub milik Streamlit Cloud */
.hdr .chip { margin-right: 120px; }
.hdr h1 { font-family: Georgia, "Times New Roman", serif; font-size: 1.75rem; font-weight: 700; margin: 0; padding: 0; color: #FFFFFF; line-height: 1.2; }
.hdr p { margin: .2rem 0 0; color: rgba(255,255,255,.85); font-size: .92rem; }
.hdr .chip { flex: none; text-align: right; color: #FFFFFF; border: 1px solid rgba(240,200,115,.55); border-radius: 40px; padding: .45rem 1.1rem; }
.hdr .chip b { display: block; font-size: .88rem; }
.hdr .chip span { font-size: .78rem; color: #F0C873; }

/* ---------- hero beranda: marun dengan pola terang dan emblem sepatu ---------- */
.hero { position: relative; overflow: hidden; border-radius: 18px; padding: 2.4rem 2.6rem; color: #FFFFFF;
  display: grid; grid-template-columns: 1fr auto; gap: 2.2rem; align-items: center;
  box-shadow: 0 10px 30px rgba(74,15,24,.25); }
.hero .pill { display: inline-block; border: 1px solid #F0C873; color: #F0C873; border-radius: 30px; padding: .35rem 1rem;
  letter-spacing: .12em; font-size: .75rem; font-weight: 700; text-transform: uppercase; }
.hero h2 { font-family: Georgia, "Times New Roman", serif; font-size: 2.55rem; line-height: 1.15; margin: 1rem 0 .8rem; padding: 0; color: #FFFFFF; font-weight: 700; }
.hero h2 em { font-style: normal; color: #F0C873; }
.hero p { font-size: 1.02rem; line-height: 1.6; opacity: .92; max-width: 760px; margin: 0; }
.hero .mini { display: flex; flex-wrap: wrap; gap: .8rem; margin-top: 1.4rem; }
.hero .mini div { border: 1px solid rgba(240,200,115,.35); background: rgba(255,255,255,.06); border-radius: 12px; padding: .8rem 1.1rem; min-width: 170px; }
.hero .mini b { display: block; font-size: 1.7rem; color: #F0C873; line-height: 1.2; }
.hero .mini span { font-size: .85rem; opacity: .9; }
.hero .emb { text-align: center; }
.hero .emb img { width: 290px; display: block; filter: drop-shadow(0 8px 18px rgba(0,0,0,.3)); }
.hero .emb div { color: #F0C873; letter-spacing: .06em; margin-top: .6rem; font-size: .95rem; }
@media (max-width: 1100px) { .hero { grid-template-columns: 1fr; } .hero .emb { display: none; } }

/* ---------- banner: kotak putih dengan garis kiri marun ---------- */
.banner { background-color: #F3E3E5; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='420' height='240' viewBox='0 0 420 240'%3E%3Ccircle cx='430' cy='-20' r='120' fill='%237A1C2B' fill-opacity='0.07'/%3E%3Ccircle cx='430' cy='-20' r='175' fill='none' stroke='%237A1C2B' stroke-opacity='0.14' stroke-width='2'/%3E%3Ccircle cx='430' cy='-20' r='230' fill='none' stroke='%237A1C2B' stroke-opacity='0.09' stroke-width='2'/%3E%3C/svg%3E"); background-repeat: no-repeat; background-position: right top;
  border: 1px solid #E2C9CC; border-radius: 14px; padding: 1.2rem 1.4rem; }
.banner .tgl { font-size: .78rem; font-weight: 700; color: #7A1C2B; }
.banner h2 { color: #1F1F1F; font-size: 1.35rem; font-weight: 700; margin: .35rem 0 .3rem; padding: 0; line-height: 1.3; }
.banner p { margin: 0; color: #5A5A5A; font-size: .93rem; max-width: 900px; }
.banner .tag { display: inline-flex; gap: .4rem; flex-wrap: wrap; margin-top: .8rem; }
.banner .tag span { background: #7A1C2B; color: #FFFFFF; border-radius: 4px; padding: .18rem .6rem; font-size: .78rem; font-weight: 600; }

/* ---------- kartu angka (seperti kotak 900 / 3 / 70/15/15 di poster) ---------- */
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 16px; }
.kpi { background: #F6E5E7; border: 1px solid #E5CBCF; border-radius: 14px; padding: 1.1rem 1.3rem 1.2rem;
  display: flex; flex-direction: column; gap: .25rem; min-height: 150px; }
.kpi .atas { display: flex; justify-content: space-between; align-items: flex-start; gap: .5rem; }
.kpi .judul { color: #4A5568; font-size: .9rem; font-weight: 700; }
.kpi .ikon { color: #FFFFFF; flex: none; width: 44px; height: 44px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center; }
.kpi .nilai { font-size: 2rem; font-weight: 800; color: #1F1F1F; line-height: 1.1; margin-top: -.2rem; }
.kpi .nilai.kecil { font-size: 1.35rem; padding: .35rem 0 .2rem; }
.kpi .ket { color: #5A5A5A; font-size: .85rem; }
.kpi .bar { height: 6px; background: rgba(0,0,0,.06); border-radius: 3px; margin-top: auto; overflow: hidden; }
.kpi .bar i { display: block; height: 100%; border-radius: 3px; }

/* ---------- daftar batang ---------- */
.blist { display: flex; flex-direction: column; gap: .62rem; padding-top: .2rem; }
.blist .row { display: grid; grid-template-columns: minmax(120px, 1.25fr) 1.6fr 56px; align-items: center; gap: .8rem; font-size: .86rem; }
.blist .nm { color: #1F1F1F; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.blist .nm small { color: #8A8280; }
.blist .trk { height: 10px; background: #EADCDC; border-radius: 0 3px 3px 0; overflow: hidden; }
.blist .trk i { display: block; height: 100%; border-radius: 0 3px 3px 0; }
.blist .v { text-align: right; font-weight: 700; color: #1F1F1F; }

/* ---------- legenda donat ---------- */
.leg { display: flex; flex-direction: column; gap: .7rem; padding-top: .8rem; }
.leg .row { display: grid; grid-template-columns: 14px 1fr auto; gap: .6rem; align-items: center; font-size: .88rem; color: #1F1F1F; }
.leg .row i { width: 12px; height: 12px; border-radius: 2px; display: block; }
.leg .row b { color: #1F1F1F; }

/* ---------- langkah: kotak pink muda bernomor seperti langkah preprocessing di poster ---------- */
.langkah { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; }
.langkah > div { background: #F0DADD; border-radius: 12px; padding: .85rem 1rem; }
.langkah .no { font-size: 1.5rem; font-weight: 700; color: #7A1C2B; line-height: 1; margin-bottom: .45rem; }
.langkah b { display: block; font-size: .9rem; color: #5C1420; margin-bottom: .15rem; }
.langkah span { font-size: .8rem; color: #5A5A5A; }

.hasil { border-radius: 6px; padding: 1.1rem 1.2rem; color: #fff; }
.hasil .lbl { font-size: .78rem; font-weight: 700; opacity: .9; }
.hasil .kls { font-size: 2.1rem; font-weight: 700; line-height: 1.1; margin: .2rem 0; }
.hasil p { margin: 0; font-size: .88rem; opacity: .95; }
</style>
"""


# gambar tema laundry sepatu (folder aset): pola latar (sepatu, gelembung sabun, tetes air, kilau) dan emblem sepatu
ASET = Path(__file__).resolve().parent.parent / "aset"


def _uri_svg(nama: str) -> str:
    teks = (ASET / nama).read_text(encoding="utf-8")
    teks = re.sub(r"<!--.*?-->", "", teks, flags=re.S)
    return "data:image/svg+xml," + quote(" ".join(teks.split()), safe="")


def _base64_svg(nama: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode((ASET / nama).read_bytes()).decode()


POLA, POLA_TERANG = _uri_svg("latar_pola.svg"), _uri_svg("latar_pola_terang.svg")


def _css_tint() -> str:    # latar halaman bermotif, st.metric dan expander dibuat seragam dengan kotak lain
    return ("<style>"
            f'[data-testid="stMain"] {{ background-color: #F4E7E3; background-image: radial-gradient(circle at 100% 0, rgba(122,28,43,.10), transparent 40%), url("{POLA}"); '
            'background-repeat: no-repeat, repeat; background-attachment: fixed, local; }'
            f'.hero {{ background: url("{POLA_TERANG}"), radial-gradient(60% 90% at 85% 50%, rgba(217,164,65,.2), transparent 60%), '
            'linear-gradient(120deg, #4A0F18, #7A1C2B 70%, #5C1420); }'
            '[data-testid="stMain"] [data-testid="stMetric"] { background: #F6E5E7; border: 1px solid #E5CBCF !important; '
            'border-radius: 14px; }'
            '[data-testid="stMain"] [data-testid="stMetricValue"], [data-testid="stMain"] [data-testid="stMetricValue"] * '
            '{ font-weight: 700 !important; color: #7A1C2B !important; }'
            '[data-testid="stMain"] [data-testid="stExpander"] details { background: #F6E5E7; border: 1px solid #E5CBCF !important; '
            'border-radius: 14px; }'
            + _css_warna_kotak() +
            "</style>")


def _css_warna_kotak() -> str:
    """Kotak ber-key tint_<warna>_... diberi latar tipis sesuai warnanya, agar tiap kotak tidak sama semua."""
    aturan = []
    for nama, w in WARNA.items():
        aturan.append(f'[class*="st-key-tint_{nama}_"] {{ background: color-mix(in srgb, {w} 9%, #FFFFFF); '
                      f'border-color: color-mix(in srgb, {w} 26%, #FFFFFF) !important; }}')
    return "".join(aturan)

def pasang_css() -> None:
    st.html(CSS + _css_tint())


def header(judul: str, sub: str) -> None:
    st.html(f"""
<div class="hdr">
  <div><h1>{html.escape(judul)}</h1><p>{html.escape(sub)}</p></div>
  <div class="chip"><b>Republik Bersih, Malang</b><span>{tanggal_id()}</span></div>
</div>""")


def hero(label: str, judul: str, sub: str, mini: list[tuple[str, str]], keterangan: str = "Bersih · Rapi · Seperti baru") -> None:
    """Banner besar beranda. Bagian judul di antara [[ ]] diberi warna emas."""
    judul_html = re.sub(r"\[\[(.+?)\]\]", r"<em>\1</em>", html.escape(judul))
    kotak = "".join(f"<div><b>{html.escape(a)}</b><span>{html.escape(b)}</span></div>" for a, b in mini)
    st.html(f"""
<div class="hero"><div><span class="pill">{html.escape(label)}</span><h2>{judul_html}</h2><p>{html.escape(sub)}</p>
<div class="mini">{kotak}</div></div>
<div class="emb"><img src="{_base64_svg('emblem_sepatu.svg')}" alt="Emblem sepatu bersih"><div>{html.escape(keterangan)}</div></div></div>""")


def banner(judul: str, sub: str, tag: list[str] | None = None) -> None:
    tags = "".join(f"<span>{html.escape(t)}</span>" for t in (tag or []))
    st.html(f"""
<div class="banner"><div class="tgl">{tanggal_id()}</div><h2>{html.escape(judul)}</h2>
<p>{html.escape(sub)}</p>{f'<div class="tag">{tags}</div>' if tags else ''}</div>""")


def kartu_kpi(daftar: list[dict]) -> None:
    """daftar berisi dict: judul, nilai, ket, ikon, warna, persen (0-1), kecil (opsional)."""
    isi = []
    for k in daftar:
        w = WARNA.get(k.get("warna", "ungu"), MARUN)
        persen = max(0.0, min(1.0, float(k.get("persen", 1.0))))
        isi.append(f"""
<div class="kpi" style="background:color-mix(in srgb, {w} 9%, #FFFFFF);border-color:color-mix(in srgb, {w} 30%, #FFFFFF)"><div class="atas"><div class="judul">{html.escape(k['judul'])}</div>
<div class="ikon" style="background:{w}">{_svg(k['ikon'], 22)}</div></div>
<div class="nilai{' kecil' if k.get('kecil') else ''}">{html.escape(str(k['nilai']))}</div>
<div class="ket">{html.escape(k.get('ket', ''))}</div>
<div class="bar"><i style="width:{persen * 100:.1f}%;background:{w}"></i></div></div>""")
    st.html(f'<div class="kpi-grid">{"".join(isi)}</div>')


def daftar_batang(baris: list[tuple[str, str, float, str, str]], maks: float = 1.0) -> None:
    """baris: (nama, keterangan kecil, nilai, teks nilai, warna hex)."""
    isi = "".join(
        f'<div class="row"><div class="nm" title="{html.escape(n)} {html.escape(s)}">{html.escape(n)} <small>{html.escape(s)}</small></div>'
        f'<div class="trk"><i style="width:{v / maks * 100:.1f}%;background:{w}"></i></div><div class="v">{html.escape(t)}</div></div>'
        for n, s, v, t, w in baris)
    st.html(f'<div class="blist">{isi}</div>')


def legenda(baris: list[tuple[str, str, str]]) -> None:
    """baris: (warna hex, nama, teks nilai)."""
    isi = "".join(f'<div class="row"><i style="background:{w}"></i><span>{html.escape(n)}</span><b>{html.escape(t)}</b></div>'
                  for w, n, t in baris)
    st.html(f'<div class="leg">{isi}</div>')


def langkah(daftar: list[tuple[str, str]]) -> None:
    isi = []
    urutan = ["biru", "oranye", "hijau", "pink", "toska"]   # tiap langkah beda warna
    for i, (j, k) in enumerate(daftar, 1):
        w = WARNA[urutan[(i - 1) % len(urutan)]]
        isi.append(f'<div style="background:color-mix(in srgb, {w} 14%, #FFFFFF);border:1px solid color-mix(in srgb, {w} 26%, #FFFFFF)">'
                   f'<div class="no" style="color:{w}">{i}</div><b>{html.escape(j)}</b><span>{html.escape(k)}</span></div>')
    isi = "".join(isi)
    st.html(f'<div class="langkah">{isi}</div>')


def kotak_hasil(kelas: str, warna: str, teks: str) -> None:
    st.html(f'<div class="hasil" style="background:{warna}">'
            f'<div class="lbl">Tingkat kesulitan</div><div class="kls">{html.escape(kelas)}</div><p>{html.escape(teks)}</p></div>')


def angka_id(x: float, desimal: int = 0) -> str:
    """Format angka gaya Indonesia: 1.260 dan 80,7."""
    s = f"{x:,.{desimal}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def persen_id(x: float, desimal: int = 1) -> str:
    return angka_id(x * 100, desimal) + "%"
