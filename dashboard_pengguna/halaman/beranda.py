import streamlit as st

from bantu import ui as U
from inti import layanan as L
from inti import tampilan as T
from inti.model import KELAS

info, eksp = U.model_dipakai()
r = L.tabel_hasil().query("kunci == @info.kunci and Eksperimen == @eksp").iloc[0]
per10 = round(r["Akurasi"] * 10)

T.header("Selamat datang", "Cek seberapa kotor sepatumu dari foto, lalu ketahui paket cuci yang cocok sebelum datang ke outlet")

T.hero(
    "Republik Bersih · Malang",
    "Sepatumu kotor [[seberapa parah]]? Cek dulu dari foto",
    "Cukup foto sepatumu. Sistem akan memperkirakan level cucinya (Easy, Medium, atau Hard) dan menyarankan paket yang "
    "cocok, jadi kamu sudah tahu gambaran layanan sebelum menyerahkan sepatu ke petugas.",
    [("1 foto", "cukup untuk satu pasang"), ("3 level", "Easy · Medium · Hard"), (f"{per10} dari 10", "sepatu ditebak tepat saat diuji")],
    keterangan="Foto · Cek · Cuci",
)

st.space("small")
with st.container(horizontal=True, gap="small"):
    st.page_link("halaman/cek_sepatu.py", label="Cek sepatu sekarang", icon=":material/photo_camera:", width="content")
    st.page_link("halaman/cek_banyak.py", label="Cek beberapa sepatu sekaligus", icon=":material/photo_library:", width="content")
    st.page_link("halaman/panduan.py", label="Tips foto yang baik", icon=":material/lightbulb:", width="content")

st.space("small")
with st.container(border=True, key="kartu_langkah"):
    st.markdown("**Caranya gampang**")
    T.langkah([
        ("Foto sepatu", "Ambil foto dari atas atau samping dengan cahaya yang cukup, atau unggah foto dari galeri."),
        ("Lihat hasilnya", "Sistem menampilkan level cuci, seberapa yakin hasilnya, dan bagian sepatu yang paling terlihat kotor."),
        ("Simpan ke daftar", "Tambahkan sepatu ke daftar cucian. Bisa lebih dari satu pasang."),
        ("Bawa ke outlet", "Tunjukkan ringkasan daftar cucian ke petugas. Petugas tetap memeriksa sepatu sebelum dicuci."),
    ])

st.space("small")
st.markdown("#### Level cuci di Republik Bersih")
st.caption("Contoh foto sepatu untuk setiap level.")
kolom = st.columns(3, gap="medium")
for c, k in zip(kolom, KELAS):
    with c:
        with st.container(border=True, key=f"kartu_lvl_{k}"):
            foto = U.foto_contoh(k)
            if foto:
                st.image(L.siapkan_citra(foto)[0], width="stretch")
            U.kartu_paket(k)

st.space("small")
with st.container(border=True, key="kartu_catatan"):
    st.markdown(":material/info: **Perlu diingat**")
    st.markdown(
        "Hasil dari foto adalah **perkiraan awal**. Level dan harga akhir tetap ditentukan petugas setelah melihat sepatu secara "
        "langsung. Foto yang kamu unggah hanya dipakai untuk pengecekan dan tidak disimpan."
    )
