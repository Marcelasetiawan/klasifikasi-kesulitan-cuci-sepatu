import streamlit as st

from bantu import ui as U
from inti import layanan as L
from inti import tampilan as T
from inti.model import KELAS

T.header("Paket layanan", "Tiga level cuci sepatu di Republik Bersih dan cara membedakannya")

pilih = st.segmented_control("Level", KELAS, default="Easy", required=True, key="pk_level", label_visibility="collapsed")

kiri, kanan = st.columns([0.45, 0.55], gap="medium")
with kiri:
    with st.container(border=True, key="kartu_pk_foto"):
        foto = U.foto_contoh(pilih)
        if foto:
            st.image(L.siapkan_citra(foto)[0], caption=f"Contoh sepatu level {pilih}", width="stretch")
with kanan:
    U.kartu_level(pilih, label="Level cuci")
    st.space("small")
    with st.container(border=True, key="kartu_pk_isi"):
        p = U.PAKET[pilih]
        st.markdown(f"**Ciri sepatu**  \n{p['ciri']}")
        st.markdown(f"**Yang dikerjakan petugas**  \n{p['layanan']}")
        st.markdown(f"**Harga**  \n{U.harga(pilih)}")
        st.markdown("**Tips perawatan di rumah**")
        U.daftar_tips(pilih)
    st.page_link("halaman/cek_sepatu.py", label="Cek level sepatumu", icon=":material/photo_camera:")

st.space("small")
st.markdown("#### Bandingkan ketiga level")
kolom = st.columns(3, gap="medium")
for c, k in zip(kolom, KELAS):
    with c:
        U.kartu_paket(k)
