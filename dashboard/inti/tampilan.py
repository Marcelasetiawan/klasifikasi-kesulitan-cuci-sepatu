"""Komponen tampilan bersama: CSS, header halaman, banner, kartu KPI, dan daftar batang.

Warna dan font utama diatur di .streamlit/config.toml. CSS di sini hanya untuk elemen yang tidak
tersedia secara bawaan di Streamlit (banner, kartu KPI berikon, daftar batang seperti contoh dashboard).
"""
from __future__ import annotations

import html
from datetime import date, datetime, timedelta, timezone

import streamlit as st

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]

# palet kartu: (warna ikon / batang, latar ikon lembut)
WARNA = {
    "ungu": "#5B3FD6", "biru": "#2563EB", "hijau": "#16A34A", "oranye": "#EA580C", "merah": "#DC2626",
    "kuning": "#F59E0B", "pink": "#DB2777", "toska": "#0D9488", "langit": "#0284C7",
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
/* header halaman (judul + chip) menempel di atas; bar bawaan Streamlit dibuat transparan
   supaya hanya tombol buka sidebar yang tampil di atas header kita */
[data-testid="stMainBlockContainer"], .block-container { padding-top: 0 !important; padding-bottom: 3rem; max-width: 1320px; }
[data-testid="stHeader"] { background: transparent; pointer-events: none; }
[data-testid="stHeader"] button, [data-testid="stHeader"] a { pointer-events: auto; }
[data-testid="stElementContainer"]:has(.hdr) { position: sticky; top: 0; z-index: 990; }
[data-testid="stSidebarHeader"] { padding: 1.2rem 1.1rem 0.6rem; }
[data-testid="stSidebarHeader"] img { height: 46px; max-width: 230px; }
[data-testid="stSidebarNav"] a { border-radius: 12px; margin: 2px 6px; padding: 0.45rem 0.8rem; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #FFFFFF; box-shadow: 0 2px 8px rgba(15, 23, 42, .18); }
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #1D4ED8 !important; font-weight: 700; }
[data-testid="stSidebarNav"] a:hover:not([aria-current="page"]) { background: rgba(255, 255, 255, .12); }
[data-testid="stNavSectionHeader"] { color: rgba(255, 255, 255, .72) !important; letter-spacing: .08em; font-size: .72rem; font-weight: 700; text-transform: uppercase; }

/* single test hanya menerima 1 foto: tombol "+" (yang sebenarnya mengganti foto) disembunyikan */
.st-key-st_unggah [data-testid="stBaseButton-borderlessIcon"] { display: none; }

/* kartu abu-biru muda untuk container berkey kartu_* (latar halaman putih) */
[class*="st-key-kartu"] { background: #F0F4FB; border-color: #D6E0F0 !important; }

/* ---------- header halaman ---------- */
/* latar pita dibuat selebar area utama dengan bayangan lebar + clip-path, garis bawah dari bayangan kedua */
.hdr { display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap;
  background: #E8EEF9; padding: 1rem 0; margin-bottom: .4rem;
  box-shadow: 0 0 0 100vmax #E8EEF9, 0 1px 0 100vmax #D3DDEF; clip-path: inset(0 -100vmax -1px -100vmax); }
.hdr > div:first-child { flex: 1 1 0; min-width: 260px; }
.hdr .chip { flex: none; }
.hdr h1 { font-size: 1.55rem; font-weight: 800; margin: 0; padding: 0; color: #0F172A; line-height: 1.25; }
.hdr p { margin: .15rem 0 0; color: #64748B; font-size: .92rem; }
.hdr .chip { display: flex; align-items: center; gap: .65rem; background: #FFFFFF; border: 1px solid #DCE4F2;
  border-radius: 999px; padding: .35rem 1rem .35rem .4rem; box-shadow: 0 1px 3px rgba(15,23,42,.05); }
.hdr .ava { width: 34px; height: 34px; border-radius: 50%; background: #1D4ED8; color: #fff; display: grid; place-items: center; }
.hdr .chip b { display: block; font-size: .86rem; color: #0F172A; }
.hdr .chip span { font-size: .74rem; color: #64748B; }

/* ---------- banner ---------- */
.banner { background: linear-gradient(120deg, #1D4ED8 0%, #2563EB 55%, #3B82F6 100%); color: #fff; border-radius: 18px;
  padding: 1.6rem 1.8rem; box-shadow: 0 10px 24px -12px rgba(29, 78, 216, .55); position: relative; overflow: hidden; }
.banner::after { content: ""; position: absolute; right: -60px; top: -60px; width: 240px; height: 240px; border-radius: 50%;
  background: rgba(255,255,255,.08); }
.banner .tgl { font-size: .74rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; opacity: .85; }
.banner h2 { color: #fff; font-size: 1.45rem; font-weight: 800; margin: .45rem 0 .3rem; padding: 0; line-height: 1.3; }
.banner p { margin: 0; opacity: .92; font-size: .93rem; max-width: 900px; }
.banner .tag { display: inline-flex; gap: .4rem; flex-wrap: wrap; margin-top: .9rem; }
.banner .tag span { background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.25); border-radius: 999px;
  padding: .2rem .7rem; font-size: .76rem; font-weight: 600; }

/* ---------- kartu KPI ---------- */
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 14px; }
.kpi { background: #F0F4FB; border: 1px solid #D6E0F0; border-radius: 16px; padding: 1rem 1.1rem 1.05rem;
  box-shadow: 0 1px 3px rgba(15,23,42,.05); display: flex; flex-direction: column; gap: .2rem; min-height: 132px; }
.kpi .atas { display: flex; justify-content: space-between; align-items: flex-start; gap: .5rem; }
.kpi .judul { color: #64748B; font-size: .83rem; font-weight: 600; }
.kpi .ikon { width: 36px; height: 36px; border-radius: 10px; display: grid; place-items: center; color: #fff; flex: none; }
.kpi .nilai { font-size: 1.75rem; font-weight: 800; color: #0F172A; line-height: 1.15; }
.kpi .nilai.kecil { font-size: 1.15rem; padding: .3rem 0 .15rem; }
.kpi .ket { color: #64748B; font-size: .8rem; }
.kpi .bar { height: 5px; background: #E5EAF3; border-radius: 99px; margin-top: auto; overflow: hidden; }
.kpi .bar i { display: block; height: 100%; border-radius: 99px; }

/* ---------- daftar batang ---------- */
.blist { display: flex; flex-direction: column; gap: .62rem; padding-top: .2rem; }
.blist .row { display: grid; grid-template-columns: minmax(120px, 1.25fr) 1.6fr 56px; align-items: center; gap: .8rem; font-size: .86rem; }
.blist .nm { color: #334155; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.blist .nm small { color: #94A3B8; }
.blist .trk { height: 9px; background: #E5EAF3; border-radius: 99px; overflow: hidden; }
.blist .trk i { display: block; height: 100%; border-radius: 99px; }
.blist .v { text-align: right; font-weight: 700; color: #0F172A; }

/* ---------- legenda donat ---------- */
.leg { display: flex; flex-direction: column; gap: .7rem; padding-top: .8rem; }
.leg .row { display: grid; grid-template-columns: 14px 1fr auto; gap: .6rem; align-items: center; font-size: .88rem; color: #334155; }
.leg .row i { width: 12px; height: 12px; border-radius: 3px; display: block; }
.leg .row b { color: #0F172A; }

/* ---------- kartu langkah & model ---------- */
.langkah { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; }
.langkah > div { border: 1px solid; border-top-width: 4px; border-radius: 14px; padding: .9rem 1rem; }
.langkah .no { width: 30px; height: 30px; border-radius: 9px; color: #fff; display: grid; place-items: center; font-weight: 800; font-size: .85rem; margin-bottom: .5rem; }
.langkah b { display: block; font-size: .9rem; color: #0F172A; margin-bottom: .15rem; }
.langkah span { font-size: .8rem; color: #475569; }

.hasil { border-radius: 16px; padding: 1.1rem 1.2rem; color: #fff; }
.hasil .lbl { font-size: .74rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; opacity: .9; }
.hasil .kls { font-size: 2.2rem; font-weight: 800; line-height: 1.1; margin: .2rem 0; }
.hasil p { margin: 0; font-size: .88rem; opacity: .95; }
</style>
"""


# kotak berwarna lembut: (latar, garis tepi, aksen). Dipakai lewat key container "tint_<warna>_..."
TINT = {
    "biru": ("#E8F0FE", "#BFD3FB", "#2563EB"), "oranye": ("#FFF1E6", "#FBCFAE", "#EA580C"),
    "hijau": ("#E7F7ED", "#B5E4C5", "#16A34A"), "ungu": ("#F2ECFE", "#D6C6FB", "#7C3AED"),
    "toska": ("#E3F6F4", "#A9E2DB", "#0D9488"), "pink": ("#FDEAF3", "#F7C1DC", "#DB2777"),
    "kuning": ("#FEF6E0", "#F6DA8E", "#D97706"),
}
URUTAN_LANGKAH = ["biru", "toska", "ungu", "oranye", "hijau", "pink", "kuning"]


def _css_tint() -> str:
    kotak = "".join(
        f'[class*="st-key-tint_{n}"] {{ background: {bg}; border-color: {gr} !important; border-top: 4px solid {ak} !important; }}'
        for n, (bg, gr, ak) in TINT.items())
    # kotak st.metric berwarna bergiliran (biru, toska, ungu, oranye, hijau) di area utama
    n = 5
    metrik = "".join(
        f'[data-testid="stMain"] [data-testid="stElementContainer"]:nth-child({n}n+{i + 1}) [data-testid="stMetric"] '
        f'{{ background: {TINT[w][0]}; border: 1px solid {TINT[w][1]} !important; border-top: 4px solid {TINT[w][2]} !important; }}'
        for i, w in enumerate(URUTAN_LANGKAH[:n]))
    # expander (galeri gambar) berwarna bergiliran
    m = 4
    ekspander = "".join(
        f'[data-testid="stMain"] :nth-child({m}n+{i + 1}) > [data-testid="stExpander"] details '
        f'{{ background: {TINT[w][0]}; border: 1px solid {TINT[w][1]} !important; border-top: 4px solid {TINT[w][2]} !important; }}'
        for i, w in enumerate(["biru", "ungu", "toska", "oranye"]))
    return "<style>" + kotak + metrik + ekspander + "</style>"


def pasang_css() -> None:
    st.html(CSS + _css_tint())


def header(judul: str, sub: str) -> None:
    st.html(f"""
<div class="hdr">
  <div><h1>{html.escape(judul)}</h1><p>{html.escape(sub)}</p></div>
  <div class="chip"><div class="ava">{_svg("orang", 18)}</div>
    <div><b>Republik Bersih</b><span>{tanggal_id()}</span></div></div>
</div>""")


def banner(judul: str, sub: str, tag: list[str] | None = None) -> None:
    tags = "".join(f"<span>{html.escape(t)}</span>" for t in (tag or []))
    st.html(f"""
<div class="banner"><div class="tgl">{tanggal_id()}</div><h2>{html.escape(judul)}</h2>
<p>{html.escape(sub)}</p>{f'<div class="tag">{tags}</div>' if tags else ''}</div>""")


def kartu_kpi(daftar: list[dict]) -> None:
    """daftar berisi dict: judul, nilai, ket, ikon, warna, persen (0-1), kecil (opsional)."""
    isi = []
    for k in daftar:
        w = WARNA[k["warna"]]
        persen = max(0.0, min(1.0, float(k.get("persen", 1.0))))
        isi.append(f"""
<div class="kpi" style="background:{w}0F;border-color:{w}40"><div class="atas"><div class="judul">{html.escape(k['judul'])}</div>
<div class="ikon" style="background:{w}">{_svg(k['ikon'], 19)}</div></div>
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
    for i, (j, k) in enumerate(daftar, 1):
        bg, gr, ak = TINT[URUTAN_LANGKAH[(i - 1) % len(URUTAN_LANGKAH)]]
        isi.append(f'<div style="background:{bg};border-color:{gr};border-top-color:{ak}"><div class="no" style="background:{ak}">{i}</div>'
                   f'<b>{html.escape(j)}</b><span>{html.escape(k)}</span></div>')
    isi = "".join(isi)
    st.html(f'<div class="langkah">{isi}</div>')


def kotak_hasil(kelas: str, warna: str, teks: str) -> None:
    st.html(f'<div class="hasil" style="background:linear-gradient(120deg,{warna},{warna}CC)">'
            f'<div class="lbl">Tingkat kesulitan</div><div class="kls">{html.escape(kelas)}</div><p>{html.escape(teks)}</p></div>')


def angka_id(x: float, desimal: int = 0) -> str:
    """Format angka gaya Indonesia: 1.260 dan 80,7."""
    s = f"{x:,.{desimal}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def persen_id(x: float, desimal: int = 1) -> str:
    return angka_id(x * 100, desimal) + "%"
