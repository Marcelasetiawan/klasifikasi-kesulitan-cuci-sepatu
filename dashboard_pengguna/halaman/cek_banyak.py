import html

import streamlit as st

from bantu import ui as U
from inti import layanan as L
from inti.model import KELAS

MAKS = 10

U.judul("Cek [[beberapa sepatu]]", f"Punya lebih dari satu pasang? Unggah sampai {MAKS} foto sekaligus, satu foto untuk satu pasang", "👟")

with st.container(border=True, key="kartu_unggah_banyak"):
    st.markdown("#### 1. Pilih foto-foto sepatunya")
    files = st.file_uploader("Foto sepatu (boleh lebih dari satu)", type=["jpg", "jpeg", "png", "heic", "webp"],
                             accept_multiple_files=True, key="cb_unggah")
    pakai_contoh = st.checkbox("Belum punya foto? Coba pakai 9 sepatu contoh", key="cb_contoh")

foto = [(f.name, f.getvalue()) for f in (files or [])][:MAKS]
if not foto and pakai_contoh:
    foto = [(f"Sepatu contoh {i}", p.read_bytes()) for i, p in enumerate(sorted(U.CONTOH_DIR.glob("*.jpg")), 1)]
if files and len(files) > MAKS:
    st.info(f"Hanya {MAKS} foto pertama yang dicek.", icon=":material/info:")

if not foto:
    st.html(f'<div style="text-align:center;margin-top:1.5rem"><div class="gelembung">Aku siap mengecek banyak sepatu sekaligus!</div>'
            f'{U.maskot("senang", 220)}</div>')
else:
    hasil, bar = [], st.progress(0.0, text="Si Kiki mulai mengecek...")
    for i, (nama, data) in enumerate(foto, 1):
        bar.progress(i / len(foto), text=f"Mengecek sepatu {i} dari {len(foto)}...")
        try:
            kelas, yakin, _ = U.nilai_sepatu(data)
            hasil.append((nama, data, kelas, yakin))
        except Exception:
            st.warning(f"{nama} tidak bisa dibaca dan dilewati.", icon=":material/broken_image:")
    bar.empty()

    jumlah = {k: sum(h[2] == k for h in hasil) for k in KELAS}
    ragu = sum(h[3] < U.AMBANG for h in hasil)
    total = sum(U.PAKET[h[2]]["harga"] for h in hasil)
    st.space("small")
    st.markdown("#### 2. Ringkasannya")
    U.chip_ringkas([(str(len(hasil)), "pasang dicek", "#FFFFFF")]
                   + [(str(jumlah[k]), f"{k} · {U.PAKET[k]['judul']}", U.PAKET[k]["muda"]) for k in KELAS]
                   + [(U.rupiah(total), "perkiraan total", "#FFF3D6")])
    if ragu:
        st.caption(f"🤔 {ragu} sepatu belum terlalu yakin ditebak. Levelnya nanti dipastikan kakak petugas.")

    st.space("small")
    with st.container(horizontal=True, vertical_alignment="center"):
        st.markdown("#### 3. Hasil tiap sepatu")
        if st.button("Masukkan semua ke daftar cucian", icon=":material/add_shopping_cart:", type="primary", key="cb_tambah"):
            baru = sum(U.tambah(n, d, k, y) for n, d, k, y in hasil)
            st.toast(f"Sip! {baru} sepatu masuk daftar cucian." if baru else "Semua sepatu ini sudah ada di daftar cucian.", icon="🧺")

    kolom = st.columns(4, gap="medium")
    for i, (nama, data, kelas, yakin) in enumerate(hasil):
        with kolom[i % 4]:
            with st.container(border=True, key=f"kartu_cb_{i}"):
                st.image(L.siapkan_citra(data)[0], width="stretch")
                kata, _ = U.keyakinan_kata(yakin)
                st.html(f'<div class="catat"><b>{html.escape(U.nama_tampil(nama))}</b><br>{U.label_level(kelas)}<br>'
                        f'<small>{"🤔 " + kata + ", dipastikan petugas" if yakin < U.AMBANG else "😊 " + kata} ({yakin:.0%})</small></div>')
