"""Dashboard Klasifikasi Tingkat Kesulitan Pembersihan Sepatu (Easy, Medium, Hard).

Jalankan dari folder ini:
    streamlit run streamlit_app.py
"""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))      # agar `import inti` selalu bisa dari halaman mana pun

from inti import layanan as L                        # noqa: E402
from inti import tampilan as T                       # noqa: E402

st.set_page_config(page_title="ShoeClean ML · Klasifikasi Kesulitan Cuci Sepatu", page_icon=":material/steps:", layout="wide")
ASET = Path(__file__).parent / "aset"
st.logo(str(ASET / "logo.svg"), size="large", icon_image=str(ASET / "logo_ikon.svg"))   # ikon biru saat sidebar ditutup
T.pasang_css()

halaman = st.navigation(
    {
        "Utama": [
            st.Page("app_pages/beranda.py", title="Dashboard", icon=":material/home:", default=True),
        ],
        "Pengujian": [
            st.Page("app_pages/single_test.py", title="Single test", icon=":material/photo_camera:"),
            st.Page("app_pages/batch_test.py", title="Batch test", icon=":material/photo_library:"),
        ],
        "Model": [
            st.Page("app_pages/model_dipakai.py", title="Model yang dipakai", icon=":material/model_training:"),
            st.Page("app_pages/kinerja.py", title="Performa model", icon=":material/leaderboard:"),
            st.Page("app_pages/augmentasi.py", title="Original vs augmented", icon=":material/compare:"),
        ],
        "Data": [
            st.Page("app_pages/dataset.py", title="Dataset & proses", icon=":material/dataset:"),
        ],
    },
    position="sidebar",
)

with st.sidebar:
    st.space("small")
    terbaik, eksp = L.model_terbaik()
    r = L.tabel_hasil().query("kunci == @terbaik.kunci and Eksperimen == @eksp").iloc[0]
    with st.container(border=True):
        st.caption("Model terbaik")
        st.markdown(f"**{terbaik.label}**  \n{eksp} · akurasi uji {T.persen_id(r['Akurasi'])}")

halaman.run()
