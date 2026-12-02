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
    naik, turun = pv[pv["Arah"] == "Naik"], pv[pv["Arah"] == "Turun"]
    cnn = pv.set_index("kunci").loc["cnn_scratch"]
    st.markdown(
        f"- Augmentasi **menaikkan** akurasi pada **{len(naik)} model** dan **menurunkan** pada **{len(turun)} model**.\n"
        f"- Kenaikan terbesar: **CNN dari nol** ({cnn['Akurasi Original']:.1%} → {cnn['Akurasi Augmented']:.1%}). "
        "Model tanpa pengetahuan awal paling butuh variasi data.\n"
        "- Model pra-latih (ResNet-50, MobileNetV3, DINOv2) sudah belajar variasi posisi/sudut dari jutaan citra, "
        "sehingga tambahan augmentasi tidak banyak membantu.\n"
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
