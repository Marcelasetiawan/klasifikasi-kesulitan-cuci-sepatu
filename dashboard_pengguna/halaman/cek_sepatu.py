import altair as alt
import pandas as pd
import streamlit as st

from bantu import ui as U
from inti import layanan as L
from inti.model import KELAS

U.judul("Cek [[satu sepatu]]", "Foto sepatumu, nanti Si Kiki kasih tahu level cuci dan harganya", "📸")

kiri, kanan = st.columns([0.45, 0.55], gap="large")
kelas = None

with kiri:
    with st.container(border=True, key="kartu_foto"):
        st.markdown("#### 1. Mana sepatunya?")
        sumber = st.segmented_control("Cara mengambil foto", ["Unggah foto", "Pakai kamera", "Coba contoh"],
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
            pilih = st.selectbox("Foto contoh", contoh, key="cs_contoh", format_func=lambda x: f"Sepatu contoh {contoh.index(x) + 1}")
            data, nama = (U.CONTOH_DIR / pilih).read_bytes(), f"Sepatu contoh {contoh.index(pilih) + 1}"
        if data is not None:
            st.image(L.siapkan_citra(data)[0], width="stretch")
        else:
            st.caption("💡 Foto seluruh sepatu di tempat terang dengan latar polos, biar tebakannya lebih tepat.")

with kanan:
    if data is None:
        with st.container(border=True, key="kartu_pink_kosong"):
            st.html(f'<div style="text-align:center;padding:1rem 0 .5rem">'
                    f'<div class="gelembung">Aku belum lihat sepatumu nih.<br>Unggah fotonya di sebelah kiri, ya!</div>{U.maskot("mikir", 240)}'
                    '<p class="catat" style="margin-top:.6rem">Mau coba dulu? Pilih <b>Coba contoh</b>.</p></div>')
    else:
        try:
            with st.spinner("Si Kiki lagi mengamati sepatumu..."):
                kelas, yakin, prob = U.nilai_sepatu(data)
        except Exception:
            st.error("Yah, fotonya tidak bisa dibaca. Coba foto lain berformat JPG, PNG, HEIC, atau WEBP.", icon=":material/broken_image:")

        if kelas is not None:
            ragu = yakin < U.AMBANG
            st.markdown("#### 2. Hasilnya")
            U.kartu_hasil(kelas, ragu)
            st.space("small")
            with st.container(border=True, key="kartu_yakin"):
                U.kotak_yakin(yakin)
                if ragu:
                    kedua = KELAS[sorted(range(3), key=lambda i: prob[i])[-2]]
                    st.caption(f"Sepatumu bisa jadi **{kelas}** ({U.harga(kelas)}) atau **{kedua}** ({U.harga(kedua)}).")
                with st.expander("Intip peluang tiap level"):
                    dfp = pd.DataFrame({"Level": KELAS, "Peluang": prob})
                    g = alt.Chart(dfp).mark_bar(cornerRadius=8, height=24, stroke="#3B1A1F", strokeWidth=2).encode(
                        x=alt.X("Peluang:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%", title=None, grid=False)),
                        y=alt.Y("Level:N", sort=KELAS, title=None),
                        color=alt.Color("Level:N", scale=alt.Scale(domain=KELAS, range=[U.PAKET[c]["muda"] for c in KELAS]), legend=None),
                        tooltip=["Level", alt.Tooltip("Peluang:Q", format=".0%")])
                    t = g.mark_text(align="left", dx=6, fontWeight=800).encode(text=alt.Text("Peluang:Q", format=".0%"),
                                                                              color=alt.value("#3B1A1F"))
                    st.altair_chart((g + t).properties(height=125, background="transparent").configure_view(stroke=None), width="stretch")

            with st.container(horizontal=True, vertical_alignment="center"):
                if st.button("Masukkan ke daftar cucian", icon=":material/add_shopping_cart:", type="primary", key="cs_tambah"):
                    if U.tambah(nama, data, kelas, yakin):
                        st.toast(f"Sip! {nama} masuk daftar cucian.", icon="🧺")
                    else:
                        st.toast("Sepatu ini sudah ada di daftar cucian.", icon="👌")
                st.page_link("halaman/pesanan.py", label="Lihat daftar cucian", icon=":material/shopping_bag:")

if kelas is not None:
    st.space("medium")
    a, b = st.columns(2, gap="large")
    with a:
        st.markdown("#### Paket yang cocok")
        U.kartu_paket(kelas)
    with b:
        with st.container(border=True, key="kartu_kuning_tips"):
            st.markdown("#### Tips dari Si Kiki")
            U.daftar_tips(kelas)

    st.space("medium")
    with st.container(border=True, key="kartu_peta"):
        st.markdown("#### Bagian mana yang paling kotor?")
        if st.toggle("Tunjukkan bagian yang diperhatikan Si Kiki", key="cs_peta"):
            with st.spinner("Menandai bagian sepatu..."):
                gambar = U.peta(data)
            p1, p2, p3 = st.columns([1, 1, 1.1], gap="medium")
            p1.image(L.siapkan_citra(data)[0], caption="Foto kamu", width="stretch")
            p2.image(gambar, caption="Yang diperhatikan Si Kiki", width="stretch")
            with p3:
                st.html('<div class="catat"><b>Cara bacanya:</b><br>🔴 <b>Merah/kuning</b> = bagian yang paling diperhatikan, biasanya '
                        "bagian kotor, bernoda, atau berlumpur.<br>🔵 <b>Biru</b> = bagian yang tidak banyak berpengaruh.<br><br>"
                        "Kalau merahnya malah di lantai atau latar, coba foto ulang dengan latar yang lebih polos, ya.</div>")
        else:
            st.caption("Nyalakan tombol di atas untuk melihat bagian sepatu yang paling menentukan hasil.")
