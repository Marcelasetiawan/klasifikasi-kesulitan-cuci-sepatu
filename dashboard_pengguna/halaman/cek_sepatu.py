import altair as alt
import pandas as pd
import streamlit as st

from bantu import ui as U
from inti import layanan as L
from inti import tampilan as T
from inti.model import KELAS

T.header("Cek satu sepatu", "Foto sepatumu, lalu lihat perkiraan level cuci dan paket yang cocok")

kiri, kanan = st.columns([0.42, 0.58], gap="medium")

with kiri:
    with st.container(border=True, key="kartu_foto"):
        st.markdown("**1 · Foto sepatumu**")
        sumber = st.segmented_control("Cara mengambil foto", ["Unggah foto", "Pakai kamera", "Coba foto contoh"],
                                      default="Unggah foto", required=True, key="cs_sumber", label_visibility="collapsed")
        data, nama = None, None
        if sumber == "Unggah foto":
            f = st.file_uploader("Pilih foto dari galeri", type=["jpg", "jpeg", "png", "heic", "webp"], key="cs_unggah")
            if f is not None:
                data, nama = f.getvalue(), f.name
        elif sumber == "Pakai kamera":
            f = st.camera_input("Arahkan kamera ke sepatu", key="cs_kamera")
            if f is not None:
                data, nama = f.getvalue(), "Foto kamera"
        else:
            contoh = sorted(p.name for p in U.CONTOH_DIR.glob("*.jpg"))
            pilih = st.selectbox("Foto contoh", contoh, key="cs_contoh",
                                 format_func=lambda x: f"Contoh {contoh.index(x) + 1}")
            data, nama = (U.CONTOH_DIR / pilih).read_bytes(), f"Contoh {contoh.index(pilih) + 1}"
        if data is not None:
            st.image(L.siapkan_citra(data)[0], width="stretch")
        else:
            st.caption(":material/lightbulb: Foto seluruh sepatu dengan cahaya terang dan latar polos agar hasilnya lebih tepat.")

with kanan:
    if data is None:
        with st.container(border=True, height=460, vertical_alignment="center", horizontal_alignment="center", key="kartu_kosong"):
            st.markdown(":material/add_a_photo: **Belum ada foto**")
            st.caption("Unggah atau ambil foto sepatu di sebelah kiri. Mau coba dulu? Pilih *Coba foto contoh*.")
    else:
        try:
            with st.spinner("Sedang melihat sepatumu..."):
                kelas, yakin, prob = U.nilai_sepatu(data)
        except Exception:
            kelas = None
            st.error("Foto tidak bisa dibaca. Coba foto lain dengan format JPG, PNG, HEIC, atau WEBP.", icon=":material/broken_image:")

        if kelas is not None:
            with st.container(border=True, key="kartu_hasil"):
                st.markdown("**2 · Hasil pengecekan**")
                U.kartu_level(kelas)
                st.space("small")
                U.kotak_yakin(yakin)
                if yakin < U.AMBANG:
                    kedua = KELAS[sorted(range(3), key=lambda i: prob[i])[-2]]
                    st.warning(f"Sepatumu bisa jadi **{kelas}** atau **{kedua}**. Petugas akan memastikan levelnya saat sepatu "
                               "diterima di outlet.", icon=":material/person_search:")

                with st.expander("Lihat peluang tiap level"):
                    dfp = pd.DataFrame({"Level": KELAS, "Peluang": prob})
                    g = alt.Chart(dfp).mark_bar(cornerRadiusEnd=6, height=22).encode(
                        x=alt.X("Peluang:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%", title=None)),
                        y=alt.Y("Level:N", sort=KELAS, title=None),
                        color=alt.Color("Level:N", scale=alt.Scale(domain=KELAS, range=[U.WARNA[c] for c in KELAS]), legend=None),
                        tooltip=["Level", alt.Tooltip("Peluang:Q", format=".0%")])
                    t = g.mark_text(align="left", dx=5, fontWeight=700).encode(text=alt.Text("Peluang:Q", format=".0%"),
                                                                              color=alt.value("#1F1F1F"))
                    st.altair_chart((g + t).properties(height=120, background="transparent"), width="stretch")

                with st.container(horizontal=True):
                    if st.button("Tambahkan ke daftar cucian", icon=":material/add_shopping_cart:", type="primary", key="cs_tambah"):
                        if U.tambah(nama, data, kelas, yakin):
                            st.toast(f"{nama} masuk ke daftar cucian (level {kelas}).", icon=":material/check_circle:")
                        else:
                            st.toast("Sepatu ini sudah ada di daftar cucian.", icon=":material/info:")
                    st.page_link("halaman/pesanan.py", label="Lihat daftar cucian", icon=":material/shopping_bag:")

    if data is not None and kelas is not None:
        a, b = st.columns(2, gap="medium")
        with a:
            with st.container(border=True, key="kartu_paket_hasil"):
                st.markdown("**Paket yang disarankan**")
                U.kartu_paket(kelas)
        with b:
            with st.container(border=True, key="kartu_tips"):
                st.markdown("**Tips merawat sepatumu**")
                U.daftar_tips(kelas)

if data is not None and kelas is not None:
    st.space("small")
    with st.container(border=True, key="kartu_peta"):
        st.markdown("**Bagian sepatu yang paling diperhatikan sistem**")
        if st.toggle("Tampilkan", key="cs_peta", help="Warna merah menandai bagian foto yang paling memengaruhi hasil."):
            with st.spinner("Menandai bagian sepatu..."):
                gambar = U.peta(data)
            p1, p2, p3 = st.columns([1, 1, 1.2], gap="medium")
            p1.image(L.siapkan_citra(data)[0], caption="Foto kamu", width="stretch")
            p2.image(gambar, caption="Bagian yang diperhatikan", width="stretch")
            with p3:
                st.markdown("Warna **merah dan kuning** adalah bagian yang paling diperhatikan sistem saat menilai sepatumu, "
                            "biasanya area yang kotor, bernoda, atau berlumpur. Warna **biru** berarti bagian itu tidak banyak "
                            "berpengaruh.")
                st.caption("Kalau warna merah justru ada di lantai atau latar, coba foto ulang dengan latar yang lebih polos.")
