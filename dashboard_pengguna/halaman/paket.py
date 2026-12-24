import streamlit as st

from bantu import ui as U
from inti import layanan as L
from inti.model import KELAS

U.judul("Paket & [[harga]]", "Tiga level cuci sepatu di Republik Bersih. Makin kotor, makin teliti dikerjakan", "🏷️")

kolom = st.columns(3, gap="medium")
for c, k in zip(kolom, KELAS):
    with c:
        U.kartu_paket(k)

st.space("medium")
st.markdown("### Lihat lebih dekat")
pilih = st.segmented_control("Level", KELAS, default="Easy", required=True, key="pk_level", label_visibility="collapsed")
p = U.PAKET[pilih]

kiri, kanan = st.columns([0.42, 0.58], gap="large")
with kiri:
    with st.container(border=True, key="kartu_pk_foto"):
        foto = U.foto_contoh(pilih)
        if foto:
            st.image(L.siapkan_citra(foto)[0], caption=f"Contoh sepatu level {pilih}", width="stretch")
with kanan:
    st.html(f'<div class="hasil-k" style="background:{p["muda"]}">{U.maskot(p["mood"], 190)}<div>'
            f'<div class="tt">Level cuci</div><div class="lv">{pilih}<small>{p["judul"]}</small></div>'
            f'<div class="gelembung kiri">{p["kata"]}</div><div class="stiker">{U.harga(pilih)}</div></div></div>')
    st.space("small")
    with st.container(border=True, key="kartu_kuning_pk"):
        st.markdown(f"**Ciri sepatu:** {p['ciri']}  \n**Yang dikerjakan:** {p['layanan']}")
        st.markdown("**Tips merawat di rumah**")
        U.daftar_tips(pilih)
    st.page_link("halaman/cek_sepatu.py", label="Cek level sepatuku", icon=":material/photo_camera:")
