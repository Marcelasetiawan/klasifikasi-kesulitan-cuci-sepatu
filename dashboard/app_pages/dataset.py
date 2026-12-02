import altair as alt
import pandas as pd
import streamlit as st

from inti import layanan as L
from inti import tampilan as T
from inti.model import HASIL_DIR, KELAS

GAMBAR = HASIL_DIR / "gambar"
R = L.ringkasan()
ds, sp = R["dataset"], R["split"]

T.header("Dataset & proses", "Ringkasan data dan setiap tahap pengolahan di notebook: akuisisi, preprocessing, transformasi, model, evaluasi, interpretasi")

with st.container(horizontal=True):
    st.metric("Total foto", ds["total"], border=True)
    for k in KELAS:
        st.metric(k, ds["per_kelas"][k], border=True)
    st.metric("Format asli", " · ".join(f"{k} {v}" for k, v in ds["format"].items()), border=True,
              help="Sebagian foto iPhone tersimpan sebagai HEIF/MPO walau berekstensi .jpg")
    st.metric("Duplikat", ds["near_duplicate_pasangan"] + R["kembar_persis"], border=True, help="Kembar persis (MD5) + near-duplicate (dHash)")

kiri, kanan = st.columns(2)
with kiri, st.container(border=True, key="tint_biru_d1"):
    st.markdown("**Pembagian data (70 / 15 / 15)**")
    dsp = pd.DataFrame([{"Subset": s, "Kelas": k, "Jumlah": R["data_folder"][s][k]}
                        for s in ("train", "train_augmented", "val", "test") for k in KELAS])
    grafik = alt.Chart(dsp).mark_bar(cornerRadiusEnd=3).encode(
        y=alt.Y("Subset:N", sort=["train", "train_augmented", "val", "test"], title=None),
        x=alt.X("sum(Jumlah):Q", title="jumlah foto"),
        color=alt.Color("Kelas:N", scale=alt.Scale(domain=KELAS, range=[L.WARNA_KELAS[k] for k in KELAS]),
                        legend=alt.Legend(orient="top", title=None)),
        order=alt.Order("Kelas:N", sort="ascending"),
        tooltip=["Subset", "Kelas", "Jumlah"],
    )
    st.altair_chart(grafik.properties(background="transparent", height=200), width="stretch")
    st.caption("Split dilakukan dulu (StratifiedGroupKFold, seed 42), disimpan ke folder terpisah, "
               "lalu hanya folder train yang diaugmentasi menjadi train_augmented.")

with kanan, st.container(border=True, key="tint_ungu_d2"):
    st.markdown("**Hyper-parameter configuration CNN**")
    tun = pd.DataFrame(R["tuning_cnn"]).T.reset_index(names="Konfigurasi")
    terbaik = R["konfig_cnn_terbaik"]
    tun["Terbaik"] = tun["Konfigurasi"] == terbaik
    st.dataframe(
        tun[["Konfigurasi", "lr", "dropout", "batch", "weight_decay", "epoch terbaik", "val acc", "val F1", "Terbaik"]],
        hide_index=True, width="stretch",
        column_config={"lr": st.column_config.NumberColumn("Learning rate", format="%g"),
                       "weight_decay": st.column_config.NumberColumn("Weight decay", format="%g"),
                       "val acc": st.column_config.NumberColumn("Akurasi val", format="percent"),
                       "val F1": st.column_config.ProgressColumn("F1 val", min_value=0, max_value=1, format="%.3f"),
                       "Terbaik": st.column_config.CheckboxColumn()},
    )
    st.caption(f"Konfigurasi {terbaik} (learning rate lebih kecil) memberi F1 validasi tertinggi dan dipakai untuk pelatihan penuh.")

# ---------------------------------------------------------------- galeri per tahap
st.subheader("Galeri visualisasi", divider="gray")
GALERI = {
    "Akuisisi": [("01_distribusi_kelas.png", "Distribusi kelas"), ("02_contoh_citra.png", "Contoh foto mentah per kelas")],
    "Preprocessing": [("03_preprocessing.png", "Resize 224 (DL), resize 256 (klasik), grayscale + blur"),
                      ("03b_segmentasi_grabcut.png", "Segmentasi sepatu dengan GrabCut")],
    "Fitur": [("05d_visualisasi_fitur_1_5.png", "Apa yang dilihat Fitur 1–5 pada contoh tiap kelas"),
              ("05_filter_sobel_edge.png", "Filter Sobel, Canny, Laplacian"),
              ("05b_filter_kanal_warna.png", "Sobel pada kanal abu-abu, a*, b* di area sepatu"),
              ("05c_sebaran_fitur.png", "Sebaran fitur representatif per kelas")],
    "Pelatihan": [("06a_tuning_hyperparameter_cnn.png", "Hyper-parameter configuration CNN"),
                  ("06_kurva_cnn_augmented.png", "Kurva CNN (Augmented)"),
                  ("07_kurva_efficientnetb0_augmented.png", "Kurva EfficientNet-B0 (Augmented)"),
                  ("08_kurva_lora_augmented.png", "Kurva LoRA (Augmented)")],
    "Evaluasi": [("09_confusion_matrix.png", "Confusion matrix seluruh model"), ("10_perbandingan_model.png", "Perbandingan akurasi & F1"),
                 ("10b_uji_ketahanan_klasik.png", "Uji ketahanan 10× pendekatan klasik")],
    "Interpretasi": [("11_importance_fitur_klasik.png", "Kelompok fitur paling berpengaruh"), ("12_gradcam.png", "Grad-CAM"),
                     ("13_attention_lora.png", "Attention map LoRA"), ("14_salah_klasifikasi.png", "Contoh salah klasifikasi model terbaik")],
}
tahap = st.segmented_control("Tahap", list(GALERI), default="Fitur", required=True, key="ds_tahap", label_visibility="collapsed")
for f, judul in GALERI[tahap]:
    if (GAMBAR / f).exists():
        with st.expander(judul, expanded=True, icon=":material/image:"):
            st.image(str(GAMBAR / f), width="stretch")
