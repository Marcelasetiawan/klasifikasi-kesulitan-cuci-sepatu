import base64
import io

import altair as alt
import pandas as pd
import streamlit as st
from PIL import Image

from inti import layanan as L
from inti import tampilan as T
from inti.model import HASIL_DIR, KELAS

DATASET_DIR = HASIL_DIR.parent / "Dataset_Sepatu_Drive"
MAKS_MODEL = 4

hasil = L.tabel_hasil()
terbaik, eksp_terbaik = L.model_terbaik()


@st.cache_data(max_entries=400, show_spinner=False)
def thumbnail(data: bytes) -> str:
    """Gambar kecil (data URI) untuk kolom foto di tabel hasil."""
    img = Image.fromarray(L.siapkan_citra(data)[0])
    img.thumbnail((112, 112))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def peta_confusion(df: pd.DataFrame) -> alt.Chart:
    cm = pd.crosstab(df["Aktual"], df["Prediksi"]).reindex(index=KELAS, columns=KELAS, fill_value=0)
    d = cm.stack().rename("Jumlah").reset_index()
    d["Persen baris"] = d["Jumlah"] / d.groupby("Aktual")["Jumlah"].transform("sum").clip(lower=1)
    kotak = alt.Chart(d).mark_rect(cornerRadius=6).encode(
        x=alt.X("Prediksi:N", sort=KELAS, axis=alt.Axis(orient="top", labelAngle=0, title="Prediksi")),
        y=alt.Y("Aktual:N", sort=KELAS, title="Aktual"),
        color=alt.Color("Persen baris:Q", scale=alt.Scale(range=["#FFFFFF", "#7A1C2B"], domain=[0, 1]), legend=None),
        tooltip=["Aktual", "Prediksi", "Jumlah", alt.Tooltip("Persen baris:Q", format=".0%")])
    angka = alt.Chart(d).mark_text(fontSize=20, fontWeight=800).encode(
        x=alt.X("Prediksi:N", sort=KELAS), y=alt.Y("Aktual:N", sort=KELAS), text="Jumlah:Q",
        color=alt.condition("datum['Persen baris'] > 0.5", alt.value("white"), alt.value("#1F1F1F")))
    return (kotak + angka).properties(height=270, background="transparent")


T.header("Batch test", "Uji banyak foto sekaligus dengan satu atau beberapa model, lalu unduh hasilnya")

# ---------------------------------------------------------------- input
kiri, kanan = st.columns([0.5, 0.5], gap="medium")
with kiri, st.container(border=True, key="tint_biru_b_foto", height="stretch"):
    st.markdown("**1 · Kumpulan foto**")
    sumber = st.segmented_control("Sumber", ["Unggah banyak foto", "Dari dataset"], default="Unggah banyak foto",
                                  required=True, key="bt_sumber", label_visibility="collapsed")
    foto: list[tuple[str, bytes, str | None]] = []           # (nama, isi file, label aktual)
    if sumber == "Unggah banyak foto":
        files = st.file_uploader("Foto sepatu (boleh lebih dari satu)", type=["jpg", "jpeg", "png", "heic", "webp"],
                                 accept_multiple_files=True, key="bt_unggah")
        foto = [(f.name, f.getvalue(), L.label_dari_nama(f.name)) for f in files or []]
        st.caption("Jika nama file diawali Easy_, Medium_, atau Hard_, label aktual dibaca dari nama file sehingga akurasi bisa dihitung.")
    else:
        split = L.split_dataset()
        PILIHAN = {"Uji (135)": ["test"], "Validasi (135)": ["val"], "Latih (630)": ["train"], "Semua (900)": ["train", "val", "test"]}
        subset = st.segmented_control("Subset data", list(PILIHAN), default="Uji (135)", required=True, key="bt_subset",
                                      help="Data dibagi 70/15/15. Hanya data uji yang benar-benar belum pernah dilihat model.")
        uji = split[split["subset"].isin(PILIHAN[subset])]
        if not DATASET_DIR.exists():
            st.warning(f"Folder dataset lokal tidak ditemukan: `{DATASET_DIR}`")
        else:
            kelas_pilih = st.pills("Kelas", KELAS, default=KELAS, selection_mode="multi", key="bt_kelas")
            uji = uji[uji["kelas"].isin(kelas_pilih or [])]
            foto = [(r.file, (DATASET_DIR / f"{int(r.label)}{r.kelas}" / r.file).read_bytes(), r.kelas) for r in uji.itertuples()]
            if subset.startswith("Uji"):
                st.caption(f"{len(foto)} foto data uji asli yang tidak pernah dipakai melatih model.")
            else:
                st.caption(f":orange[{len(foto)} foto. Foto latih/validasi sudah dilihat model saat pelatihan atau pemilihan model, "
                           "sehingga akurasinya akan lebih tinggi dari kemampuan sebenarnya. Untuk menilai model, pakai subset Uji.]")
    if foto:
        jml = pd.Series([a for _, _, a in foto if a]).value_counts().reindex(KELAS, fill_value=0)
        st.markdown(f"**{len(foto)} foto siap diuji** · " + " · ".join(f"{k} {jml[k]}" for k in KELAS))

with kanan, st.container(border=True, key="tint_ungu_b_model", height="stretch"):
    st.markdown("**2 · Pilih model**")
    opsi = [m.kunci for m in L.MODEL]
    model_pilih = st.multiselect(f"Model (maksimal {MAKS_MODEL})", opsi, default=[terbaik.kunci], max_selections=MAKS_MODEL,
                                 key="bt_model", format_func=lambda k: f"{L.MODEL_BY_KUNCI[k].kelompok.split('.')[0]} · {L.MODEL_BY_KUNCI[k].label}")
    eksp_pilih = st.segmented_control("Skenario data latih", L.EKSPERIMEN + ["Keduanya"], default=eksp_terbaik, required=True, key="bt_eksp")
    ambang = st.slider("Ambang keyakinan otomatis", 0.40, 0.95, 0.70, 0.05, key="bt_ambang", format="%.2f",
                       help="Prediksi dengan keyakinan di bawah ambang ditandai 'Cek petugas'.")
    eksp_list = L.EKSPERIMEN if eksp_pilih == "Keduanya" else [eksp_pilih]
    n_run = len(foto) * len(model_pilih) * len(eksp_list)
    st.caption(f"Total prediksi: **{n_run}**. Model Fitur 1–4 menghitung segmentasi GrabCut, sehingga lebih lama per foto.")
    jalan = st.button("Jalankan batch test", icon=":material/play_arrow:", type="primary", key="bt_jalan",
                      disabled=not foto or not model_pilih, width="stretch")

# ---------------------------------------------------------------- proses
if jalan:
    baris, bar = [], st.progress(0.0, text="Memuat model...")
    i = 0
    for kunci in model_pilih:
        m = L.MODEL_BY_KUNCI[kunci]
        for e in eksp_list:
            for nama, isi, aktual in foto:
                i += 1
                bar.progress(i / n_run, text=f"{m.label} [{e}] · {nama} ({i}/{n_run})")
                try:
                    k, p = L.prediksi(kunci, e, isi)
                except Exception as err:          # foto rusak
                    baris.append({"File": nama, "Model": m.label, "Skenario": e, "Prediksi": None, "Keyakinan": None,
                                  "Aktual": aktual, "Status": f"Gagal: {err}"})
                    continue
                y = None if p is None else float(p.max())
                baris.append({
                    "Foto": thumbnail(isi), "File": nama, "Model": m.label, "Skenario": e, "Prediksi": KELAS[k], "Keyakinan": y,
                    **{f"P({c})": (None if p is None else float(p[j])) for j, c in enumerate(KELAS)},
                    "Aktual": aktual, "Benar": None if aktual is None else aktual == KELAS[k],
                    "Status": "Cek petugas" if (y is None or y < ambang) else "Otomatis",
                })
    bar.empty()
    st.session_state.bt_hasil = pd.DataFrame(baris)
    st.session_state.bt_ambang_pakai = ambang

df = st.session_state.get("bt_hasil")
if df is None or df.empty:
    with st.container(border=True, key="tint_toska_b_kosong", height=200, vertical_alignment="center", horizontal_alignment="center"):
        st.markdown(":material/photo_library: **Belum ada hasil**")
        st.caption("Pilih kumpulan foto dan model, lalu tekan *Jalankan batch test*.")
    st.stop()

# ---------------------------------------------------------------- ringkasan per model
st.space("small")
ok = df.dropna(subset=["Prediksi"])
punya_label = ok["Aktual"].notna().any()
ring = []
for (mdl, e), g in ok.groupby(["Model", "Skenario"], sort=False):
    kunci = next(m.kunci for m in L.MODEL if m.label == mdl)
    gl = g[g["Aktual"].notna()]
    ring.append({"Model": mdl, "Skenario": e, "Jumlah foto": len(g),
                 **{k: int((g["Prediksi"] == k).sum()) for k in KELAS},
                 "Cek petugas": int((g["Status"] == "Cek petugas").sum()),
                 "Akurasi batch": (gl["Benar"].mean() if len(gl) else None),
                 "Akurasi uji (Colab)": hasil.query("kunci == @kunci and Eksperimen == @e")["Akurasi"].iloc[0]})
ring = pd.DataFrame(ring)

with st.container(border=True, key="tint_toska_b_ring"):
    st.markdown("**Ringkasan per model**")
    st.dataframe(ring, hide_index=True, width="stretch", column_config={
        "Akurasi batch": st.column_config.ProgressColumn(min_value=0, max_value=1, format="percent",
                                                        help="Dihitung dari foto yang memiliki label aktual"),
        "Akurasi uji (Colab)": st.column_config.NumberColumn(format="percent", help="Akurasi model pada 135 citra uji saat evaluasi di notebook. Hasil di dashboard bisa "
                                                                       "selisih 1–2 foto karena versi library pembaca & pengolah gambar di Colab "
                                                                       "berbeda dengan di server dashboard."),
    })
    st.download_button("Unduh semua hasil (CSV)", df.drop(columns=["Foto"], errors="ignore").to_csv(index=False).encode("utf-8"),
                       file_name="hasil_batch_test.csv", mime="text/csv", icon=":material/download:", key="bt_unduh")

# ---------------------------------------------------------------- detail satu model
opsi_run = [f"{r.Model} [{r.Skenario}]" for r in ring.itertuples()]
st.space("small")
with st.container(horizontal=True, vertical_alignment="bottom"):
    pilih = st.selectbox("Lihat detail", opsi_run, key="bt_detail")
mdl, e = pilih.rsplit(" [", 1)
g = ok[(ok["Model"] == mdl) & (ok["Skenario"] == e.rstrip("]"))]
gl = g[g["Aktual"].notna()]
n = len(g)

kpi = [dict(judul="Foto diuji", nilai=n, ket=f"{mdl.split(':')[0]} · {e.rstrip(']')}", ikon="foto", warna="ungu", persen=1)]
kpi += [dict(judul=f"Prediksi {k}", nilai=int((g['Prediksi'] == k).sum()), ket=f"{T.persen_id((g['Prediksi'] == k).mean())} dari batch",
             ikon=i, warna=w, persen=(g["Prediksi"] == k).mean())
        for k, i, w in zip(KELAS, ["daun", "tetes", "api"], ["hijau", "oranye", "merah"])]
kpi.append(dict(judul="Perlu cek petugas", nilai=int((g["Status"] == "Cek petugas").sum()),
                ket=f"keyakinan < {st.session_state.get('bt_ambang_pakai', ambang):.0%}", ikon="awas", warna="kuning",
                persen=(g["Status"] == "Cek petugas").mean()))
if len(gl):
    kpi.append(dict(judul="Akurasi batch", nilai=T.persen_id(gl["Benar"].mean()), ket=f"{int(gl['Benar'].sum())} dari {len(gl)} benar",
                    ikon="target", warna="toska", persen=gl["Benar"].mean()))
T.kartu_kpi(kpi)
st.space("small")

if len(gl):
    a, b = st.columns([0.42, 0.58], gap="medium")
    with a, st.container(border=True, key="tint_biru_b_cm", height="stretch"):
        st.markdown("**Confusion matrix batch**")
        st.altair_chart(peta_confusion(gl), width="stretch")
        st.caption(f"Salah 2 level (Easy ↔ Hard): {int(((gl['Aktual'] == 'Easy') & (gl['Prediksi'] == 'Hard')).sum() + ((gl['Aktual'] == 'Hard') & (gl['Prediksi'] == 'Easy')).sum())} foto")
    with b, st.container(border=True, key="tint_hijau_b_kelas", height="stretch"):
        st.markdown("**Akurasi per kelas**")
        per = gl.groupby("Aktual")["Benar"].mean().reindex(KELAS)
        jml = gl.groupby("Aktual").size().reindex(KELAS).fillna(0).astype(int)
        nbenar = gl.groupby("Aktual")["Benar"].sum().reindex(KELAS).fillna(0).astype(int)
        T.daftar_batang([(k, f"({nbenar[k]} dari {jml[k]} benar)" if jml[k] else "(tidak ada foto)",
                          0 if pd.isna(per[k]) else per[k],
                          "–" if pd.isna(per[k]) else T.persen_id(per[k]), L.WARNA_KELAS[k]) for k in KELAS])
        if 0 < jml[jml > 0].min() < 10:
            st.caption("Foto per kelas masih sedikit, jadi satu foto salah langsung mengubah akurasi kelas itu dengan besar. "
                       "Untuk angka yang bisa dibandingkan dengan Colab, jalankan di 135 foto data uji (Dari dataset → Uji).")
        salah = gl[~gl["Benar"].astype(bool)]
        if len(salah):
            st.space("small")
            st.markdown(f"**Contoh salah prediksi** ({len(salah)} foto)")
            with st.container(horizontal=True, gap="small"):
                for r in salah.head(8).itertuples():
                    st.image(base64.b64decode(r.Foto.split(",", 1)[1]), caption=f"{r.File}: {r.Aktual} → {r.Prediksi}", width=96)

with st.container(border=True, key="tint_oranye_b_tabel"):
    filt = st.segmented_control("Tampilkan", ["Semua", "Salah", "Cek petugas"], default="Semua", required=True, key="bt_filter")
    t = g if filt == "Semua" else (g[g["Benar"] == False] if filt == "Salah" else g[g["Status"] == "Cek petugas"])  # noqa: E712
    # kolom Hasil: teks jelas apakah prediksi sama dengan label aktual (hanya tampilan, tidak bisa diubah)
    t = t.assign(Hasil=t["Benar"].map(lambda b: "–" if b is None or pd.isna(b) else ("✅ Benar" if b else "❌ Salah")))
    kolom = ["Foto", "File", "Prediksi", "Keyakinan", *[f"P({c})" for c in KELAS], "Status"] + (["Aktual", "Hasil"] if punya_label else [])
    st.dataframe(t[kolom], hide_index=True, width="stretch", row_height=64, column_config={
        "Foto": st.column_config.ImageColumn("Foto", width="small"),
        "Keyakinan": st.column_config.ProgressColumn(min_value=0, max_value=1, format="percent"),
        **{f"P({c})": st.column_config.NumberColumn(format="percent") for c in KELAS},
        "Hasil": st.column_config.TextColumn("Hasil", help="Benar jika prediksi model sama dengan label aktual dari nama file"),
    })
