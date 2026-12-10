import altair as alt
import pandas as pd
import streamlit as st

from inti import layanan as L
from inti import tampilan as T
from inti.model import HASIL_DIR

GAMBAR = HASIL_DIR / "gambar"
R = L.ringkasan()
DF = R["data_folder"]
hasil = L.tabel_hasil()

T.header("Original vs augmented", "Setiap model dilatih dua kali dengan data latih berbeda, lalu diuji pada data uji asli yang sama. "
         "Augmentasi (flip, rotasi ±15° + zoom, perspektif, Gaussian noise) hanya diterapkan pada data latih.")

with st.container(horizontal=True):
    st.metric("Data latih Original", f"{DF['train']['Total']} foto", border=True, help="Folder Dataset_Split/train")
    st.metric("Data latih Augmented", f"{DF['train_augmented']['Total']} foto", f"+{DF['train_augmented']['Total'] - DF['train']['Total']} salinan",
              border=True, help="Folder Dataset_Split/train_augmented")
    st.metric("Validasi / uji", f"{DF['val']['Total']} / {DF['test']['Total']} foto", "tetap foto asli", delta_color="off", delta_arrow="off", border=True)

# ---------------------------------------------------------------- perubahan akurasi
pv = hasil.pivot_table(index=["kunci", "Model", "Kelompok"], columns="Eksperimen", values=["Akurasi", "F1-macro"]).reset_index()
pv.columns = [" ".join(c).strip() for c in pv.columns]
pv["Perubahan"] = pv["Akurasi Augmented"] - pv["Akurasi Original"]
pv["Arah"] = pv["Perubahan"].map(lambda d: "Naik" if d > 0.001 else ("Turun" if d < -0.001 else "Tetap"))
urutan = [m.label for m in L.MODEL]

kiri, kanan = st.columns([0.55, 0.45])
with kiri, st.container(border=True, key="tint_biru_a1"):
    st.markdown("**Perubahan akurasi uji karena augmentasi** (Augmented − Original)")
    b = alt.Chart(pv).encode(
        y=alt.Y("Model:N", sort=urutan, title=None, axis=alt.Axis(labelLimit=260)),
        x=alt.X("Perubahan:Q", title="poin persentase", axis=alt.Axis(format="+.0%")),
        color=alt.Color("Arah:N", scale=alt.Scale(domain=["Naik", "Tetap", "Turun"], range=["#16A34A", "#94A3B8", "#DC2626"]),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["Model", alt.Tooltip("Akurasi Original:Q", format=".1%"), alt.Tooltip("Akurasi Augmented:Q", format=".1%"),
                 alt.Tooltip("Perubahan:Q", format="+.1%")],
    )
    nol = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#475569").encode(x="x:Q")
    st.altair_chart((b.mark_bar(cornerRadius=3) + nol).properties(background="transparent", height=alt.Step(26)), width="stretch")

with kanan, st.container(border=True, key="tint_ungu_a2"):
    st.markdown("**Ringkasan**")
    naik, turun, tetap = pv[pv["Arah"] == "Naik"], pv[pv["Arah"] == "Turun"], pv[pv["Arah"] == "Tetap"]
    atas, bawah = pv.loc[pv["Perubahan"].idxmax()], pv.loc[pv["Perubahan"].idxmin()]
    st.markdown(
        f"- Augmentasi **menaikkan** akurasi pada **{len(naik)} model**, **menurunkan** pada **{len(turun)} model**"
        + (f", dan **tetap** pada **{len(tetap)} model**" if len(tetap) else "") + ".\n"
        f"- Kenaikan terbesar: **{atas['Model']}** ({atas['Akurasi Original']:.1%} → {atas['Akurasi Augmented']:.1%}).\n"
        f"- Penurunan terbesar: **{bawah['Model']}** ({bawah['Akurasi Original']:.1%} → {bawah['Akurasi Augmented']:.1%}).\n"
        "- Jadi efek augmentasi bergantung pada model; tidak selalu menaikkan hasil.\n"
        "- Data uji hanya 135 citra: perubahan 2–4 poin setara 3–6 citra, masih bisa dipengaruhi variasi acak pelatihan."
    )

with st.container(border=True, key="tint_toska_a3"):
    st.markdown("**Akurasi & F1-macro data uji per eksperimen**")
    st.dataframe(
        pv[["Model", "Kelompok", "Akurasi Original", "Akurasi Augmented", "Perubahan", "F1-macro Original", "F1-macro Augmented"]],
        hide_index=True, width="stretch",
        column_config={
            "Akurasi Original": st.column_config.ProgressColumn(min_value=0, max_value=1, format="percent"),
            "Akurasi Augmented": st.column_config.ProgressColumn(min_value=0, max_value=1, format="percent"),
            "Perubahan": st.column_config.NumberColumn(format="%+.3f", help="Selisih akurasi (proporsi). 0,037 = +3,7 poin"),
            "F1-macro Original": st.column_config.NumberColumn(format="%.3f"),
            "F1-macro Augmented": st.column_config.NumberColumn(format="%.3f"),
        },
    )

# ---------------------------------------------------------------- visualisasi per kelas (10 model, Original vs Augmented)
st.subheader("Visualisasi per kelas: seluruh model, Original vs Augmented", divider="gray")
st.caption("Bagian A: Fitur 1–5 pada satu foto latih asli dan salinan augmentasinya. "
           "Bagian B: Grad-CAM (CNN dan transfer learning), attention (LoRA), dan prediksi kelima model SVM pada satu foto uji, "
           "dengan baris atas model Original dan baris bawah model Augmented. Teks hijau = prediksi benar, merah = salah.")
PER_KELAS = {
    "Easy": ("15_visual_semua_easy.png",
             "Pada foto uji Easy, kesepuluh model menebak benar pada kedua skenario. Grad-CAM EfficientNet-B0 jatuh pada bagian depan sepatu."),
    "Medium": ("15_visual_semua_medium.png",
               "Pada foto uji Medium, CNN Original benar tetapi CNN Augmented menebak Hard, dan Fitur 1 Original juga salah; model lain benar. "
               "Perhatian model transfer learning banyak mengarah ke lantai di sekitar sepatu."),
    "Hard": ("15_visual_semua_hard.png",
             "Pada foto uji Hard, kesepuluh model menebak benar pada kedua skenario. Fitur 4 hanya menghitung area sepatu, "
             "sedangkan Fitur 1–3 ikut menangkap garis lantai."),
}
for tab, (kelas, (f, ket)) in zip(st.tabs(list(PER_KELAS)), PER_KELAS.items()):
    with tab, st.container(border=True, key=f"tint_{dict(Easy='hijau', Medium='oranye', Hard='pink')[kelas]}_kelas_{kelas.lower()}"):
        if (GAMBAR / f).exists():
            st.image(str(GAMBAR / f), width="stretch")
            st.caption(ket)
        else:
            st.warning(f"Gambar `{f}` tidak ditemukan di folder hasil.")

# ---------------------------------------------------------------- visualisasi tiap model (16_visual_model_01..10)
st.subheader("Visualisasi tiap model: Original vs Augmented", divider="gray")
st.caption("Satu gambar untuk setiap model. Kiri: apa yang dilihat model pada 2 foto uji per kelas (SVM Fitur 1–5 = peta fitur, "
           "CNN dan transfer learning = Grad-CAM, LoRA = attention), baris atas model Original dan baris bawah model Augmented; "
           "bingkai hijau = prediksi benar, merah = salah. Kanan: akurasi per kelas pada seluruh 135 foto uji.")
TIAP_MODEL = ["Fitur 1: Sobel", "Fitur 2: + Canny + Laplacian", "Fitur 3: + warna", "Fitur 4: klasik ditingkatkan",
              "Fitur 5: DINOv2 + SVM", "CNN dari nol", "ResNet-50", "MobileNetV3", "EfficientNet-B0", "LoRA DINOv2"]
pilih_m = st.selectbox("Pilih model", TIAP_MODEL, index=8, key="aug_tiap_model")
f = f"16_visual_model_{TIAP_MODEL.index(pilih_m) + 1:02d}.png"
with st.container(border=True, key="tint_ungu_a5"):
    if (GAMBAR / f).exists():
        st.image(str(GAMBAR / f), width="stretch")
    else:
        st.warning(f"Gambar `{f}` tidak ditemukan di folder hasil.")

# ---------------------------------------------------------------- visual
st.subheader("Visualisasi", divider="gray")
GAMBAR_AUG = {
    "Contoh augmentasi": ("04_augmentasi.png", "Setiap jenis augmentasi pada satu foto latih per kelas; kolom terakhir adalah salinan yang disimpan."),
    "Jumlah data latih": ("04a_jumlah_data_augmentasi.png", "Jumlah foto latih per kelas sebelum dan sesudah augmentasi."),
    "Ruang fitur (PCA)": ("05e_ruang_fitur_original_vs_augmented.png", "Sebaran data latih di ruang Fitur 1–5. Tanda × = salinan augmentasi; terlihat mengisi celah di sekitar data asli."),
    "Kurva pelatihan": ("10d_kurva_original_vs_augmented.png", "Akurasi validasi per epoch model deep learning pada kedua eksperimen."),
    "Akurasi per model": ("10c_original_vs_augmented.png", "Akurasi dan F1-macro data uji per model, Original vs Augmented."),
}
pilih = st.segmented_control("Gambar", list(GAMBAR_AUG), default="Contoh augmentasi", required=True, key="aug_gambar",
                             label_visibility="collapsed")
f, ket = GAMBAR_AUG[pilih]
with st.container(border=True, key="tint_oranye_a4"):
    if (GAMBAR / f).exists():
        st.image(str(GAMBAR / f), width="stretch")
        st.caption(ket)
    else:
        st.warning(f"Gambar `{f}` tidak ditemukan di folder hasil.")
