import streamlit as st

from bantu import ui as U
from inti import layanan as L
from inti.model import KELAS

U.sambutan()

st.space("small")
with st.container(horizontal=True, gap="small"):
    st.page_link("halaman/cek_sepatu.py", label="Cek sepatuku sekarang", icon=":material/photo_camera:", width="content")
    st.page_link("halaman/cek_banyak.py", label="Punya banyak sepatu?", icon=":material/photo_library:", width="content")
    st.page_link("halaman/panduan.py", label="Tips foto yang bagus", icon=":material/lightbulb:", width="content")

st.space("medium")
st.markdown("### Caranya gampang banget")
U.langkah([
    ("📸", "Foto sepatumu", "Foto dari atas atau samping di tempat terang. Bisa juga unggah dari galeri."),
    ("👀", "Si Kiki menebak", "Kamu dapat level cuci, paket, harga, dan bagian sepatu yang paling kotor."),
    ("🧺", "Masukkan ke daftar", "Punya beberapa pasang? Tambahkan semuanya ke daftar cucian."),
    ("🏪", "Bawa ke outlet", "Tunjukkan nota ke kakak petugas. Petugas tetap mengecek sepatu sebelum dicuci."),
])

st.space("medium")
st.markdown("### Kenalan sama 3 level cuci")
kolom = st.columns(3, gap="medium")
for c, k in zip(kolom, KELAS):
    with c:
        with st.container(border=True, key=f"kartu_lvl_{k}"):
            foto = U.foto_contoh(k)
            if foto:
                st.image(L.siapkan_citra(foto)[0], width="stretch")
            U.kartu_paket(k)

st.space("medium")
with st.container(border=True, key="kartu_kuning_catatan"):
    st.html('<div class="catat">💡 <b>Ingat, ya:</b> hasil dari foto itu <b>perkiraan awal</b>. Level dan harga akhir tetap '
            "dipastikan kakak petugas setelah melihat sepatumu langsung. Fotomu cuma dipakai untuk pengecekan dan tidak disimpan.</div>")
