import pandas as pd
import streamlit as st

from inti import layanan as L
from inti import tampilan as T

R = L.ringkasan()
hasil = L.tabel_hasil()
terbaik, eksp_terbaik = L.model_terbaik()
WARNA_TEKS = {"I. Fitur + SVM": "blue", "II. Deep learning": "red", "III. Transfer learning": "orange", "IV. LoRA": "violet"}
PENDEKATAN = {
    "I. Fitur + SVM": ("Klasik: fitur citra + SVM",
                       "Fitur dihitung dengan filter (Sobel, Canny, Laplacian), warna, tekstur, atau embedding DINOv2, "
                       "lalu diklasifikasikan oleh Support Vector Machine yang hyper-parameternya dicari dengan GridSearchCV."),
    "II. Deep learning": ("CNN dari nol + hyper-parameter configuration",
                          f"Jaringan konvolusi dilatih dari bobot acak. Lima konfigurasi (learning rate, dropout, batch, weight decay) "
                          f"dibandingkan pada data validasi, dan konfigurasi {R['konfig_cnn_terbaik']} dipilih untuk pelatihan penuh."),
    "III. Transfer learning": ("Transfer learning",
                               "Model pra-latih ImageNet dipakai ulang. Fase 1 melatih classifier baru, fase 2 melakukan fine-tuning "
                               "sebagian lapisan dengan learning rate kecil."),
    "IV. LoRA": ("LoRA (Low-Rank Adaptation)",
                 "Adapter berpangkat rendah disisipkan pada DINOv2-small sehingga hanya sebagian kecil parameter yang dilatih."),
}

T.header("Model yang dipakai", "Sepuluh model dari empat pendekatan, masing-masing dilatih dengan skenario Original dan Augmented")

# ---------------------------------------------------------------- ringkasan pendekatan
T.kartu_kpi([
    dict(judul=kel, nilai=f"{sum(m.kelompok == kel for m in L.MODEL)} model", ket=PENDEKATAN[kel][0], ikon=ik, warna=w,
         persen=hasil[hasil["Kelompok"] == kel]["Akurasi"].max())
    for kel, ik, w in zip(PENDEKATAN, ["grid", "lapis", "kilau", "target"], ["biru", "merah", "oranye", "pink"])
])
st.caption("Batang di bawah kartu menunjukkan akurasi uji tertinggi pada pendekatan tersebut.")

with st.container(border=True, key="tint_toska_skenario"):
    st.markdown("**Skenario eksperimen**")
    a, b = st.columns(2)
    with a:
        st.markdown("**Original**")
        st.caption(f"Model dilatih dengan {R['data_folder']['train']['Total']} foto asli pada folder train.")
    with b:
        st.markdown(":red[**Augmented**]")
        st.caption(f"Model dilatih dengan {R['data_folder']['train_augmented']['Total']} foto: foto asli + satu salinan hasil "
                   "augmentasi (flip, rotasi ±15° + zoom, perspektif, Gaussian noise) per foto.")
    st.caption(f"Kedua skenario divalidasi dan diuji pada data yang sama: {R['data_folder']['val']['Total']} foto validasi "
               f"dan {R['data_folder']['test']['Total']} foto uji asli.")

# ---------------------------------------------------------------- detail per pendekatan
tab = st.tabs([f"{k}" for k in PENDEKATAN])
for t, kel in zip(tab, PENDEKATAN):
    with t:
        judul, isi = PENDEKATAN[kel]
        st.markdown(f"#### :{WARNA_TEKS[kel]}[{judul}]")
        st.caption(isi)
        for urut, m in enumerate([m for m in L.MODEL if m.kelompok == kel]):
            d = L.DESKRIPSI[m.kunci]
            ho = R["model"][f"{m.dasar} [Original]"]
            ha = R["model"][f"{m.dasar} [Augmented]"]
            warna_kotak = ["biru", "oranye", "hijau", "pink", "toska"][urut % 5]   # tiap kotak model beda warna
            with st.container(border=True, key=f"tint_{warna_kotak}_m_{m.kunci}"):
                kiri, kanan = st.columns([0.6, 0.4], gap="medium")
                with kiri:
                    with st.container(horizontal=True, vertical_alignment="center"):
                        st.markdown(f"**{m.label}**")
                        if m.kunci == terbaik.kunci:
                            st.badge(f"Model terbaik ({eksp_terbaik})", icon=":material/trophy:", color="red")
                    st.markdown(d["cara"])
                    with st.container(horizontal=True):
                        st.badge(d["input"], icon=":material/image:", color="gray")
                        if ho.get("param_dilatih"):
                            st.badge(f"{T.angka_id(ho['param_dilatih'])} parameter dilatih", icon=":material/tune:", color="gray")
                with kanan:
                    tb = pd.DataFrame({
                        "Skenario": L.EKSPERIMEN,
                        "Akurasi uji": [ho["akurasi"], ha["akurasi"]],
                        "F1-macro": [ho["f1_macro"], ha["f1_macro"]],
                        "F1 validasi": [ho["val_f1"], ha["val_f1"]],
                    })
                    st.dataframe(tb, hide_index=True, width="stretch", column_config={
                        "Akurasi uji": st.column_config.ProgressColumn(min_value=0, max_value=1, format="percent", width="small"),
                        "F1-macro": st.column_config.NumberColumn("F1 uji", format="%.3f"),
                        "F1 validasi": st.column_config.NumberColumn("F1 val", format="%.3f", help="F1-macro data validasi"),
                    })
                    sel = ha["akurasi"] - ho["akurasi"]
                    arah = "naik" if sel > 0.001 else ("turun" if sel < -0.001 else "tetap")
                    st.caption(f"Augmentasi: akurasi {arah} {abs(sel) * 100:.1f} poin".replace(".", ","))

with st.container(horizontal=True):
    st.page_link("app_pages/single_test.py", label="Coba model di Single test", icon=":material/photo_camera:")
    st.page_link("app_pages/batch_test.py", label="Coba model di Batch test", icon=":material/photo_library:")
    st.page_link("app_pages/kinerja.py", label="Bandingkan performa", icon=":material/leaderboard:")
