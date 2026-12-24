import streamlit as st

from bantu import ui as U
from inti import layanan as L
from inti import tampilan as T
from inti.model import KELAS

MAKS = 10

T.header("Cek beberapa sepatu", f"Punya lebih dari satu pasang? Unggah sampai {MAKS} foto sekaligus, satu foto untuk satu pasang")

with st.container(border=True, key="kartu_unggah_banyak"):
    st.markdown("**1 · Pilih foto sepatu**")
    files = st.file_uploader("Foto sepatu (boleh lebih dari satu)", type=["jpg", "jpeg", "png", "heic", "webp"],
                             accept_multiple_files=True, key="cb_unggah")
    pakai_contoh = st.checkbox("Belum punya foto? Coba dengan 9 foto contoh", key="cb_contoh")

foto = [(f.name, f.getvalue()) for f in (files or [])][:MAKS]
if not foto and pakai_contoh:
    foto = [(f"Contoh {i}", p.read_bytes()) for i, p in enumerate(sorted(U.CONTOH_DIR.glob("*.jpg")), 1)]
if files and len(files) > MAKS:
    st.info(f"Hanya {MAKS} foto pertama yang dicek.", icon=":material/info:")

if not foto:
    st.caption("Hasil pengecekan akan muncul di sini setelah foto dipilih.")
else:
    hasil, bar = [], st.progress(0.0, text="Sedang melihat sepatu...")
    for i, (nama, data) in enumerate(foto, 1):
        bar.progress(i / len(foto), text=f"Sedang melihat sepatu {i} dari {len(foto)}...")
        try:
            kelas, yakin, _ = U.nilai_sepatu(data)
            hasil.append((nama, data, kelas, yakin))
        except Exception:
            st.warning(f"{nama} tidak bisa dibaca dan dilewati.", icon=":material/broken_image:")
    bar.empty()

    jumlah = {k: sum(h[2] == k for h in hasil) for k in KELAS}
    ragu = sum(h[3] < U.AMBANG for h in hasil)
    st.markdown("**2 · Ringkasan**")
    T.kartu_kpi([dict(judul="Sepatu dicek", nilai=len(hasil), ket="pasang", ikon="foto", persen=1)]
                + [dict(judul=f"Level {k}", nilai=jumlah[k], ket=U.PAKET[k]["judul"], ikon=i, persen=jumlah[k] / max(len(hasil), 1))
                   for k, i in zip(KELAS, ["daun", "tetes", "api"])]
                + [dict(judul="Dipastikan petugas", nilai=ragu, ket="hasil kurang yakin", ikon="orang", persen=ragu / max(len(hasil), 1))])

    st.space("small")
    with st.container(horizontal=True, vertical_alignment="center"):
        st.markdown("**3 · Hasil tiap sepatu**")
        if st.button("Tambahkan semua ke daftar cucian", icon=":material/add_shopping_cart:", type="primary", key="cb_tambah"):
            baru = sum(U.tambah(n, d, k, y) for n, d, k, y in hasil)
            st.toast(f"{baru} sepatu ditambahkan ke daftar cucian." if baru else "Semua sepatu ini sudah ada di daftar cucian.",
                     icon=":material/check_circle:")

    kolom = st.columns(4, gap="small")
    for i, (nama, data, kelas, yakin) in enumerate(hasil):
        with kolom[i % 4]:
            with st.container(border=True, key=f"kartu_cb_{i}"):
                st.image(L.siapkan_citra(data)[0], width="stretch")
                st.markdown(f"**{U.nama_tampil(nama)}**")
                st.badge(f"{kelas} · {U.PAKET[kelas]['judul']}", color={"Easy": "green", "Medium": "orange", "Hard": "red"}[kelas])
                kata, _ = U.keyakinan_kata(yakin)
                if yakin < U.AMBANG:
                    st.caption(f":material/person_search: {kata} ({yakin:.0%}), dipastikan petugas")
                else:
                    st.caption(f":material/task_alt: {kata} ({yakin:.0%})")
