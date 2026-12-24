"""Dashboard pengguna: cek tingkat kesulitan cuci sepatu dari sudut pandang pelanggan Republik Bersih.

Model, preprocessing, dan tema diambil dari folder ../dashboard (tidak diubah).
Jalankan dari folder repo:
    streamlit run dashboard_pengguna/streamlit_app.py
"""
import sys
from pathlib import Path

import streamlit as st

DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DIR))                       # bantu/
sys.path.insert(0, str(DIR.parent / "dashboard"))  # inti/ (model, layanan, tampilan) milik dashboard utama

from bantu import ui as U                          # noqa: E402
from inti import tampilan as T                     # noqa: E402

st.set_page_config(page_title="ShoeClean · Cek Sepatu Republik Bersih", page_icon=":material/steps:", layout="wide")
st.logo(str(T.ASET / "logo.svg"), size="large", icon_image=str(T.ASET / "logo_ikon.svg"))
U.pasang_css()

halaman = st.navigation(
    {
        "Mulai": [
            st.Page("halaman/beranda.py", title="Beranda", icon=":material/home:", default=True),
        ],
        "Cek sepatu": [
            st.Page("halaman/cek_sepatu.py", title="Cek satu sepatu", icon=":material/photo_camera:"),
            st.Page("halaman/cek_banyak.py", title="Cek beberapa sepatu", icon=":material/photo_library:"),
            st.Page("halaman/pesanan.py", title="Daftar cucian saya", icon=":material/shopping_bag:"),
        ],
        "Info": [
            st.Page("halaman/paket.py", title="Paket layanan", icon=":material/local_laundry_service:"),
            st.Page("halaman/panduan.py", title="Panduan & tanya jawab", icon=":material/help:"),
        ],
    },
    position="sidebar",
)

kotak_sidebar = st.sidebar.empty()   # diisi setelah halaman jalan, agar jumlah sepatu langsung ikut bertambah

halaman.run()

jumlah = len(U.daftar())
with kotak_sidebar.container(border=True):
    st.caption("Daftar cucian saya")
    st.markdown(f"**{jumlah} sepatu**  \n" + ("belum ada sepatu dicek" if jumlah == 0 else "siap dibawa ke outlet"))
