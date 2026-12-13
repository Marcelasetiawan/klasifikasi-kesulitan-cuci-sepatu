import altair as alt
import pandas as pd
import streamlit as st

from inti import layanan as L
from inti import tampilan as T
from inti.model import KELAS

hasil = L.tabel_hasil()
terbaik, eksp_terbaik = L.model_terbaik()
tb = hasil.query("kunci == @terbaik.kunci and Eksperimen == @eksp_terbaik").iloc[0]

T.header("Performa model", "Seluruh angka dihitung pada 135 citra uji asli. Model terbaik dipilih berdasarkan F1-macro data validasi.")

# ---------------------------------------------------------------- KPI model terbaik
with st.container(horizontal=True):
    st.metric("Model terbaik", terbaik.label, eksp_terbaik, delta_color="off", delta_arrow="off", border=True)
    st.metric("Akurasi uji", f"{tb['Akurasi']:.1%}", border=True)
    st.metric("F1-macro uji", f"{tb['F1-macro']:.3f}", border=True)
    st.metric("F1 validasi", f"{tb['F1 validasi']:.3f}", border=True, help="Dasar pemilihan model terbaik")
    st.metric("Salah 2 level", f"{tb['Salah 2 level']:.1%}", border=True, help="Easy diprediksi Hard atau sebaliknya")

# ---------------------------------------------------------------- filter
with st.container(horizontal=True, vertical_alignment="bottom"):
    kelompok = st.pills("Kelompok", sorted(hasil["Kelompok"].unique()), selection_mode="multi",
                        default=sorted(hasil["Kelompok"].unique()), key="kin_kelompok")
    eksp = st.segmented_control("Eksperimen", ["Keduanya"] + L.EKSPERIMEN, default="Keduanya", required=True, key="kin_eksp")
    metrik = st.segmented_control("Metrik", ["Akurasi", "F1-macro", "F1 validasi", "Salah 2 level"], default="Akurasi",
                                  required=True, key="kin_metrik")

df = hasil[hasil["Kelompok"].isin(kelompok or [])]
if eksp != "Keduanya":
    df = df[df["Eksperimen"] == eksp]
if df.empty:
    st.info("Pilih minimal satu kelompok model.", icon=":material/filter_alt:")
    st.stop()

with st.container(border=True, key="tint_biru_k1"):
    st.markdown(f"**{metrik} per model**")
    urutan = [m.label for m in L.MODEL if m.label in set(df["Model"])]
    dasar = alt.Chart(df).encode(
        y=alt.Y("Model:N", sort=urutan, title=None, axis=alt.Axis(labelLimit=260)),
        yOffset=alt.YOffset("Eksperimen:N", sort=L.EKSPERIMEN),
        x=alt.X(f"{metrik}:Q", title=None, axis=alt.Axis(format="%" if metrik != "F1-macro" and metrik != "F1 validasi" else ".2f"),
                scale=alt.Scale(domain=[0, 1] if metrik != "Salah 2 level" else [0, max(0.2, df[metrik].max() * 1.15)])),
        color=alt.Color("Eksperimen:N", scale=alt.Scale(domain=L.EKSPERIMEN, range=[L.WARNA_EKSP[e] for e in L.EKSPERIMEN]),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["Model", "Eksperimen", alt.Tooltip("Akurasi:Q", format=".1%"), alt.Tooltip("F1-macro:Q", format=".3f"),
                 alt.Tooltip("F1 validasi:Q", format=".3f"), alt.Tooltip("Salah 2 level:Q", format=".1%")],
    )
    fmt = ".0%" if metrik in ("Akurasi", "Salah 2 level") else ".2f"
    grafik = dasar.mark_bar(cornerRadiusEnd=3) + dasar.mark_text(align="left", dx=3, fontSize=11).encode(
        text=alt.Text(f"{metrik}:Q", format=fmt), color=alt.value("#1F1F1F"))
    st.altair_chart(grafik.properties(background="transparent", height=alt.Step(15 if eksp == "Keduanya" else 26)), width="stretch")
    if metrik == "Salah 2 level":
        st.caption("Semakin kecil semakin baik: persentase sepatu Easy yang diprediksi Hard atau sebaliknya (kesalahan harga paling mahal).")

# ---------------------------------------------------------------- tabel peringkat
with st.container(border=True, key="tint_ungu_k2"):
    st.markdown("**Tabel peringkat**")
    kolom = ["Model", "Kelompok", "Eksperimen", "Akurasi", "F1-macro", "Precision", "Recall", "F1 validasi",
             "Salah 2 level", "Under-estimate", "Over-estimate", "Waktu latih (s)", "Inferensi (ms)"]
    st.dataframe(
        df.sort_values("F1 validasi", ascending=False)[kolom], hide_index=True, width="stretch",
        column_config={
            "Akurasi": st.column_config.ProgressColumn(min_value=0, max_value=1, format="percent"),
            "F1-macro": st.column_config.ProgressColumn(min_value=0, max_value=1, format="%.3f"),
            "Precision": st.column_config.NumberColumn(format="%.3f"),
            "Recall": st.column_config.NumberColumn(format="%.3f"),
            "F1 validasi": st.column_config.NumberColumn(format="%.3f", help="Dasar pemilihan model terbaik"),
            "Salah 2 level": st.column_config.NumberColumn(format="percent"),
            "Under-estimate": st.column_config.NumberColumn(format="percent", help="Diprediksi lebih mudah (harga terlalu murah)"),
            "Over-estimate": st.column_config.NumberColumn(format="percent", help="Diprediksi lebih sulit (harga terlalu mahal)"),
            "Waktu latih (s)": st.column_config.NumberColumn(format="%.0f"),
            "Inferensi (ms)": st.column_config.NumberColumn(format="%.2f", help="Waktu prediksi per citra di GPU Colab"),
        },
    )
    st.caption("Diurutkan menurut F1 validasi. Data uji hanya 135 citra, sehingga selisih 1 citra = 0,74 poin akurasi.")

# ---------------------------------------------------------------- detail satu model
st.subheader("Detail model", divider="gray")
with st.container(horizontal=True, vertical_alignment="bottom"):
    opsi = [m.kunci for m in L.MODEL]
    kunci = st.selectbox("Model", opsi, index=opsi.index(terbaik.kunci), format_func=lambda k: L.MODEL_BY_KUNCI[k].label, key="kin_detail")
    e_det = st.segmented_control("Eksperimen", L.EKSPERIMEN, default=eksp_terbaik, required=True, key="kin_detail_eksp")
r = hasil.query("kunci == @kunci and Eksperimen == @e_det").iloc[0]
cm = L.confusion(kunci, e_det)

kiri, kanan = st.columns(2)
with kiri, st.container(border=True, key="tint_toska_k3"):
    st.markdown("**Confusion matrix (data uji)**")
    dcm = pd.DataFrame([{"Aktual": KELAS[i], "Prediksi": KELAS[j], "Jumlah": cm[i][j], "Benar": i == j}
                        for i in range(3) for j in range(3)])
    dcm["Persen baris"] = dcm["Jumlah"] / dcm.groupby("Aktual")["Jumlah"].transform("sum")
    peta = alt.Chart(dcm).mark_rect(cornerRadius=4).encode(
        x=alt.X("Prediksi:N", sort=KELAS, axis=alt.Axis(orient="top", labelAngle=0)),
        y=alt.Y("Aktual:N", sort=KELAS),
        color=alt.Color("Persen baris:Q", scale=alt.Scale(range=["#FFFFFF", "#7A1C2B"], domain=[0, 1]), legend=None),
        tooltip=["Aktual", "Prediksi", "Jumlah", alt.Tooltip("Persen baris:Q", format=".0%")],
    )
    angka = alt.Chart(dcm).mark_text(fontSize=18, fontWeight=600).encode(
        x=alt.X("Prediksi:N", sort=KELAS), y=alt.Y("Aktual:N", sort=KELAS), text="Jumlah:Q",
        color=alt.condition("datum['Persen baris'] > 0.5", alt.value("white"), alt.value("#1F1F1F")))
    st.altair_chart((peta + angka).properties(background="transparent", height=280), width="stretch")
    benar = sum(cm[i][i] for i in range(3))
    st.caption(f"Diagonal = prediksi benar ({benar} dari {sum(map(sum, cm))} citra). "
               f"Salah 2 level (Easy ↔ Hard): {cm[0][2] + cm[2][0]} citra.")

with kanan, st.container(border=True, key="tint_oranye_k4"):
    st.markdown("**Kinerja per kelas**")
    dk = pd.DataFrame([{"Kelas": k, "Ukuran": u, "Nilai": r[f"{u} {k}"]} for k in KELAS for u in ("Akurasi", "F1")])
    batang = alt.Chart(dk).mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X("Kelas:N", sort=KELAS, title=None, axis=alt.Axis(labelAngle=0)),
        xOffset=alt.XOffset("Ukuran:N"),
        y=alt.Y("Nilai:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%"), title=None),
        color=alt.Color("Ukuran:N", scale=alt.Scale(range=["#7A1C2B", "#A9A19F"]), legend=alt.Legend(orient="top", title=None)),
        tooltip=["Kelas", "Ukuran", alt.Tooltip("Nilai:Q", format=".1%")],
    )
    st.altair_chart(batang.properties(background="transparent", height=230), width="stretch")
    with st.container(horizontal=True):
        st.metric("Tepat level", f"{r['Akurasi']:.1%}", border=True)
        st.metric("Terlalu murah", f"{r['Under-estimate']:.1%}", border=True, help="Under-estimate: potensi rugi")
        st.metric("Terlalu mahal", f"{r['Over-estimate']:.1%}", border=True, help="Over-estimate: potensi pelanggan batal")
