import altair as alt
import pandas as pd
import streamlit as st

from inti import layanan as L
from inti import tampilan as T
from inti.model import KELAS

R = L.ringkasan()
hasil = L.tabel_hasil()
terbaik, eksp_terbaik = L.model_terbaik()
tb = hasil.query("kunci == @terbaik.kunci and Eksperimen == @eksp_terbaik").iloc[0]
ds, df_ = R["dataset"], R["data_folder"]
WARNA_TEKS = {"I. Fitur + SVM": "blue", "II. Deep learning": "red", "III. Transfer learning": "orange", "IV. LoRA": "violet"}

T.header("Dashboard", "Gambaran umum dataset, model, dan performa klasifikasi tingkat kesulitan pembersihan sepatu")

T.hero(
    "Klasifikasi citra · Laundry sepatu",
    "Klasifikasi [[Tingkat Kesulitan]] Pembersihan Sepatu (Easy, Medium, Hard) Berbasis Citra",
    "Sistem memperkirakan level Easy, Medium, atau Hard dari foto sepatu untuk membantu petugas Republik Bersih "
    "memilih paket layanan dengan cepat dan konsisten. Tersedia 10 model dari empat pendekatan: fitur + SVM, CNN, "
    "transfer learning, dan LoRA DINOv2.",
    [(T.angka_id(ds["total"]), "foto sepatu berlabel"), (str(len(L.MODEL)), "model × 2 skenario"),
     (T.persen_id(tb["Akurasi"]), "akurasi uji terbaik")],
)
st.space("small")

# ---------------------------------------------------------------- KPI
total = ds["total"]
T.kartu_kpi([
    dict(judul="Total citra", nilai=T.angka_id(total), ket="foto sepatu berlabel", ikon="foto", warna="ungu", persen=1),
    dict(judul="Kelas Easy", nilai=ds["per_kelas"]["Easy"], ket=f"{T.persen_id(ds['per_kelas']['Easy'] / total)} dari total",
         ikon="daun", warna="hijau", persen=ds["per_kelas"]["Easy"] / total),
    dict(judul="Kelas Medium", nilai=ds["per_kelas"]["Medium"], ket=f"{T.persen_id(ds['per_kelas']['Medium'] / total)} dari total",
         ikon="tetes", warna="oranye", persen=ds["per_kelas"]["Medium"] / total),
    dict(judul="Kelas Hard", nilai=ds["per_kelas"]["Hard"], ket=f"{T.persen_id(ds['per_kelas']['Hard'] / total)} dari total",
         ikon="api", warna="merah", persen=ds["per_kelas"]["Hard"] / total),
    dict(judul="Data latih Augmented", nilai=T.angka_id(df_["train_augmented"]["Total"]),
         ket=f"{df_['train']['Total']} asli + {df_['train_augmented']['Total'] - df_['train']['Total']} salinan", ikon="kilau",
         warna="kuning", persen=df_["train"]["Total"] / df_["train_augmented"]["Total"]),
    dict(judul="Model dilatih", nilai=len(hasil), ket=f"{len(L.MODEL)} model × 2 skenario", ikon="lapis", warna="biru", persen=1),
    dict(judul="Model terbaik", nilai=terbaik.label, kecil=True, ket=f"{eksp_terbaik} · F1 validasi {T.angka_id(tb['F1 validasi'], 3)}",
         ikon="piala", warna="pink", persen=tb["F1 validasi"]),
    dict(judul="Akurasi uji terbaik", nilai=T.persen_id(tb["Akurasi"]), ket=f"F1-macro {T.angka_id(tb['F1-macro'], 3)} · 135 citra uji",
         ikon="target", warna="toska", persen=tb["Akurasi"]),
])
st.space("small")

# ---------------------------------------------------------------- pembagian data & peringkat model
kiri, kanan = st.columns([0.45, 0.55], gap="medium")
with kiri, st.container(border=True, key="tint_biru_split", height="stretch"):
    st.markdown("**Pembagian data**")
    st.caption("Split 70/15/15 per kelas, augmentasi hanya pada data latih")
    sp = pd.DataFrame([{"Subset": n, "Jumlah": df_[s]["Total"]} for s, n in
                       [("train", "Latih"), ("val", "Validasi"), ("test", "Uji")]])
    warna_sp = ["#7A1C2B", "#C9932B", "#4A5568"]
    a, b = st.columns([0.55, 0.45], vertical_alignment="center")
    with a:
        donat = alt.Chart(sp).mark_arc(innerRadius=70, outerRadius=105, cornerRadius=3, padAngle=0.01).encode(
            theta="Jumlah:Q",
            color=alt.Color("Subset:N", scale=alt.Scale(domain=sp["Subset"].tolist(), range=warna_sp), legend=None),
            tooltip=["Subset", "Jumlah"])
        tengah = alt.Chart(pd.DataFrame({"t": [T.angka_id(total)], "s": ["citra"]}))
        teks = tengah.mark_text(fontSize=26, fontWeight=800, color="#1F1F1F", dy=-8).encode(text="t:N") + \
            tengah.mark_text(fontSize=12, color="#5A5A5A", dy=16).encode(text="s:N")
        st.altair_chart((donat + teks).properties(height=230, background="transparent"), width="stretch")
    with b:
        T.legenda([(w, n, f"{j} · {T.persen_id(j / total)}") for w, n, j in zip(warna_sp, sp["Subset"], sp["Jumlah"])]
                  + [("#C0687A", "Latih Augmented", f"{df_['train_augmented']['Total']}")])

with kanan, st.container(border=True, key="tint_oranye_peringkat", height="stretch"):
    st.markdown("**10 hasil akurasi uji tertinggi**")
    st.caption("Dari 20 model (10 model × skenario Original dan Augmented)")
    top = hasil.sort_values(["Akurasi", "F1 validasi"], ascending=False).head(10)
    T.daftar_batang([(r.Model.split(":")[0], f"[{r.Eksperimen}]", r.Akurasi, T.persen_id(r.Akurasi),
                      L.WARNA_KELOMPOK[r.Kelompok]) for r in top.itertuples()], maks=1.0)
    st.caption("Warna batang: :blue[■] Klasik  :red[■] CNN  :orange[■] Transfer learning  :violet[■] LoRA")

st.space("small")

# ---------------------------------------------------------------- alur sistem
with st.container(border=True, key="tint_ungu_alur"):
    st.markdown("**Cara kerja sistem**")
    T.langkah([
        ("Input foto", "Unggah, ambil dari kamera, atau pilih contoh data uji."),
        ("Preprocessing", "Koreksi orientasi EXIF, resize 224 × 224 (deep learning) dan 256 × 256 (filter klasik)."),
        ("Ekstraksi & model", "Fitur filter + SVM, CNN, transfer learning, atau LoRA sesuai pilihan."),
        ("Prediksi kelas", "Easy, Medium, atau Hard beserta tingkat keyakinan model."),
        ("Rekomendasi paket", "Keyakinan di bawah ambang ditandai untuk dicek petugas."),
    ])

# ---------------------------------------------------------------- model yang dipakai
st.space("small")
with st.container(border=True, key="tint_langit_model"):
    with st.container(horizontal=True, vertical_alignment="center"):
        st.markdown("**Model yang digunakan**")
        st.space("stretch")
        st.page_link("app_pages/model_dipakai.py", label="Lihat penjelasan lengkap", icon=":material/arrow_forward:")
    kol = st.columns(4)
    for c, (kel, warna) in zip(kol, L.WARNA_KELOMPOK.items()):
        anggota = [m for m in L.MODEL if m.kelompok == kel]
        sub = hasil[hasil["Kelompok"] == kel]
        best = sub.loc[sub["Akurasi"].idxmax()]
        with c, st.container(border=True, height="stretch", key=f"tint_{L.TINT_KELOMPOK[kel]}_beranda"):
            st.markdown(f"**:{WARNA_TEKS[kel]}[{kel}]**")
            for m in anggota:
                st.markdown(f"- {m.label}")
            st.caption(f"Akurasi uji tertinggi: **{T.persen_id(best['Akurasi'])}** ({best['Model'].split(':')[0]}, {best['Eksperimen']})")

# ---------------------------------------------------------------- performa ringkas per kelas
st.space("small")
kiri, kanan = st.columns([0.55, 0.45], gap="medium")
with kiri, st.container(border=True, key="tint_pink_ori_aug", height="stretch"):
    st.markdown("**Akurasi uji: Original vs Augmented**")
    st.caption("Pengaruh augmentasi data latih pada setiap model")
    urutan = [m.label.split(":")[0] for m in L.MODEL]
    d = hasil.assign(Nama=hasil["Model"].str.split(":").str[0])
    grafik = alt.Chart(d).mark_bar(cornerRadiusEnd=4, height=9).encode(
        y=alt.Y("Nama:N", sort=urutan, title=None, axis=alt.Axis(labelLimit=200)),
        yOffset=alt.YOffset("Eksperimen:N", sort=L.EKSPERIMEN),
        x=alt.X("Akurasi:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%", title=None)),
        color=alt.Color("Eksperimen:N", scale=alt.Scale(domain=L.EKSPERIMEN, range=[L.WARNA_EKSP[e] for e in L.EKSPERIMEN]),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["Model", "Eksperimen", alt.Tooltip("Akurasi:Q", format=".1%"), alt.Tooltip("F1-macro:Q", format=".3f")])
    st.altair_chart(grafik.properties(height=alt.Step(11), background="transparent"), width="stretch")

with kanan, st.container(border=True, key="tint_toska_kelas", height="stretch"):
    st.markdown(f"**Akurasi per kelas model terbaik**")
    st.caption(f"{terbaik.label} [{eksp_terbaik}] pada 135 citra uji")
    T.daftar_batang([(k, "", tb[f"Akurasi {k}"], T.persen_id(tb[f"Akurasi {k}"]), L.WARNA_KELAS[k]) for k in KELAS])
    st.space("small")
    cm = L.confusion(terbaik.kunci, eksp_terbaik)
    benar = sum(cm[i][i] for i in range(3))
    with st.container(horizontal=True):
        st.metric("Prediksi benar", f"{benar} / {sum(map(sum, cm))}", border=True)
        st.metric("Salah 2 level", f"{cm[0][2] + cm[2][0]} citra", border=True, help="Easy diprediksi Hard atau sebaliknya")
    st.page_link("app_pages/kinerja.py", label="Lihat performa semua model", icon=":material/arrow_forward:")
