import altair as alt
import pandas as pd
import streamlit as st

from inti import layanan as L
from inti import tampilan as T
from inti.model import HASIL_DIR, KELAS

DATASET_DIR = HASIL_DIR.parent / "Dataset_Sepatu_Drive"
WARNA_BADGE = {"Easy": "green", "Medium": "orange", "Hard": "red"}

hasil = L.tabel_hasil()
terbaik, eksp_terbaik = L.model_terbaik()

T.header("Single test", "Uji satu foto sepatu dengan model pilihan, lalu lihat kelas, keyakinan, dan bagian foto yang diperhatikan model")

kiri, kanan = st.columns([0.42, 0.58], gap="medium")

# ---------------------------------------------------------------- input
with kiri:
    with st.container(border=True, key="tint_biru_input"):
        st.markdown("**1 · Foto sepatu**")
        sumber = st.segmented_control("Sumber foto", ["Unggah", "Kamera", "Contoh dataset"], default="Unggah",
                                      required=True, key="st_sumber", label_visibility="collapsed")
        data, label_aktual, nama_foto = None, None, None
        if sumber == "Unggah":
            f = st.file_uploader("Foto sepatu", type=["jpg", "jpeg", "png", "heic", "webp"], key="st_unggah",
                                 help="Single test memakai satu foto. Untuk mengganti, hapus foto dengan tanda ✕ lalu unggah lagi. "
                                      "Untuk menguji banyak foto sekaligus, pakai menu Batch test.")
            if f is not None:
                data, nama_foto = f.getvalue(), f.name
                label_aktual = L.label_dari_nama(f.name)
        elif sumber == "Kamera":
            f = st.camera_input("Arahkan kamera ke sepatu", key="st_kamera")
            if f is not None:
                data, nama_foto = f.getvalue(), "foto kamera"
        else:
            split = L.split_dataset()
            NAMA_SUBSET = {"test": "Uji", "val": "Validasi", "train": "Latih"}
            subset = st.segmented_control(
                "Subset data", ["Uji (135)", "Validasi (135)", "Latih (630)", "Semua (900)"], default="Uji (135)",
                required=True, key="st_subset",
                help="Data dibagi 70/15/15. Hanya data uji yang benar-benar belum pernah dilihat model.")
            if subset.startswith("Uji"):
                uji = split.query("subset == 'test'")
            elif subset.startswith("Validasi"):
                uji = split.query("subset == 'val'")
            elif subset.startswith("Latih"):
                uji = split.query("subset == 'train'")
            else:
                uji = split
            if not subset.startswith("Uji"):
                st.caption(":orange[Foto latih sudah dipakai untuk melatih model, dan foto validasi dipakai untuk memilih model. "
                           "Prediksi pada foto ini cenderung lebih bagus dari kemampuan sebenarnya.]")
            if not DATASET_DIR.exists():
                st.warning(f"Folder dataset lokal tidak ditemukan: `{DATASET_DIR}`")
            else:
                info_f = uji.set_index("file")
                pilih = st.selectbox(f"Foto ({len(uji)})", uji["file"].tolist(), key="st_contoh",
                                     format_func=lambda x: f"{x}  ·  label {info_f.loc[x, 'kelas']}  ·  data {NAMA_SUBSET[info_f.loc[x, 'subset']].lower()}")
                baris = info_f.loc[pilih]
                path = DATASET_DIR / f"{int(baris['label'])}{baris['kelas']}" / pilih
                data, label_aktual, nama_foto = path.read_bytes(), baris["kelas"], pilih
        if data is not None:
            st.image(L.siapkan_citra(data)[0], caption=f"{nama_foto} (input model 224 × 224)", width="stretch")

    with st.container(border=True, key="tint_ungu_pilih"):
        st.markdown("**2 · Pilih model**")
        kelompok = st.pills("Pendekatan", list(L.WARNA_KELOMPOK), default=terbaik.kelompok, key="st_kelompok",
                            label_visibility="collapsed")
        opsi = [m.kunci for m in L.MODEL if kelompok is None or m.kelompok == kelompok]
        kunci = st.selectbox("Model", opsi, index=opsi.index(terbaik.kunci) if terbaik.kunci in opsi else 0, key="st_model",
                             format_func=lambda k: L.MODEL_BY_KUNCI[k].label + ("  ★ terbaik" if k == terbaik.kunci else ""))
        eksp = st.segmented_control("Skenario data latih", L.EKSPERIMEN, default=eksp_terbaik, required=True, key="st_eksp",
                                    help="Original = dilatih dengan 630 foto asli. Augmented = 630 foto asli + 630 salinan hasil augmentasi.")
        ambang = st.slider("Ambang keyakinan otomatis", 0.40, 0.95, 0.70, 0.05, key="st_ambang", format="%.2f",
                           help="Di bawah ambang ini, prediksi tidak dipakai otomatis dan petugas diminta mengecek sepatu.")
        r = hasil.query("kunci == @kunci and Eksperimen == @eksp").iloc[0]
        st.caption(f"{L.DESKRIPSI[kunci]['ringkas']} · akurasi uji **{T.persen_id(r['Akurasi'])}** · F1-macro {T.angka_id(r['F1-macro'], 3)}")

# ---------------------------------------------------------------- hasil
with kanan:
    if data is None:
        with st.container(border=True, height=460, vertical_alignment="center", horizontal_alignment="center", key="tint_toska_kosong"):
            st.markdown(":material/add_a_photo: **Belum ada foto**")
            st.caption("Pilih sumber foto di sebelah kiri. Untuk mencoba cepat, pilih *Contoh dataset*.")
        st.stop()

    info = L.MODEL_BY_KUNCI[kunci]
    with st.spinner("Memprediksi..."):
        try:
            k, prob = L.prediksi(kunci, eksp, data)
        except Exception as e:                       # foto rusak / format tak dikenal
            st.error(f"Foto tidak dapat diproses: {e}")
            st.stop()
    kelas = KELAS[k]
    yakin = None if prob is None else float(prob.max())
    otomatis = yakin is not None and yakin >= ambang

    with st.container(border=True, key="tint_toska_hasil"):
        T.kotak_hasil(kelas, L.WARNA_KELAS[kelas], L.KRITERIA[kelas])
        with st.container(horizontal=True):
            st.badge(f"Rekomendasi paket {kelas}", icon=":material/local_laundry_service:", color=WARNA_BADGE[kelas])
            st.badge(f"{info.label.split(':')[0]} · {eksp}", icon=":material/model_training:", color="blue")
            if label_aktual is not None:
                if label_aktual == kelas:
                    st.badge(f"Sesuai label aktual ({label_aktual})", icon=":material/check_circle:", color="green")
                else:
                    st.badge(f"Label aktual: {label_aktual}", icon=":material/cancel:", color="red")

        with st.container(horizontal=True):
            st.metric("Keyakinan", "–" if yakin is None else T.persen_id(yakin, 0), border=True,
                      help="Probabilitas tertinggi dari model. Model SVM Fitur 1–4 tidak menghasilkan probabilitas.")
            st.metric("Akurasi uji model", T.persen_id(r["Akurasi"]), border=True)
            st.metric("F1 validasi", T.angka_id(r["F1 validasi"], 3), border=True)

        if yakin is None:
            st.info(f"Rekomendasi: **paket {kelas}**. Model SVM ini tidak memberi tingkat keyakinan, "
                    "jadi sebaiknya tetap dikonfirmasi petugas.", icon=":material/info:")
        elif otomatis:
            st.success(f"Keyakinan {yakin:.0%} ≥ ambang {ambang:.0%}: estimasi **paket {kelas}** dapat diberikan langsung.",
                       icon=":material/task_alt:")
        else:
            st.warning(f"Keyakinan {yakin:.0%} < ambang {ambang:.0%}: model ragu. **Petugas perlu mengecek sepatu** "
                       f"sebelum menentukan paket (dugaan sementara: {kelas}).", icon=":material/person_search:")

        if prob is not None:
            dfp = pd.DataFrame({"Kelas": KELAS, "Probabilitas": prob})
            grafik = alt.Chart(dfp).mark_bar(cornerRadiusEnd=6, height=24).encode(
                x=alt.X("Probabilitas:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%", title=None)),
                y=alt.Y("Kelas:N", sort=KELAS, title=None),
                color=alt.Color("Kelas:N", scale=alt.Scale(domain=KELAS, range=[L.WARNA_KELAS[c] for c in KELAS]), legend=None),
                tooltip=["Kelas", alt.Tooltip("Probabilitas:Q", format=".1%")],
            )
            teks = grafik.mark_text(align="left", dx=5, fontWeight=700).encode(
                text=alt.Text("Probabilitas:Q", format=".0%"), color=alt.value("#0F172A"))
            aturan = alt.Chart(pd.DataFrame({"x": [ambang]})).mark_rule(strokeDash=[4, 3], color="#64748B").encode(x="x:Q")
            st.altair_chart((grafik + teks + aturan).properties(height=135, background="transparent"), width="stretch")
            st.caption("Garis putus-putus = ambang keyakinan otomatis.")

    if info.punya_peta:
        with st.container(border=True, key="tint_oranye_peta"):
            st.markdown("**Bagian foto yang diperhatikan model**")
            if st.toggle("Tampilkan peta perhatian", key="st_peta",
                         help="Grad-CAM untuk CNN/transfer learning, attention rollout untuk LoRA. Merah = paling berpengaruh."):
                with st.spinner("Menghitung peta perhatian..."):
                    peta = L.peta_perhatian(kunci, eksp, data)
                a, b = st.columns(2)
                a.image(L.siapkan_citra(data)[0], caption="Foto", width="stretch")
                b.image(peta, caption="Grad-CAM" if info.jenis != "lora" else "Attention rollout", width="stretch")
                st.caption("Model yang baik fokus pada noda atau lumpur di sepatu, bukan pada lantai atau latar belakang.")

# ---------------------------------------------------------------- bandingkan semua model
st.space("small")
with st.container(border=True, key="tint_pink_banding"):
    st.markdown("**Bandingkan semua model pada foto ini**")
    with st.container(horizontal=True, vertical_alignment="bottom"):
        eksp_semua = st.segmented_control("Skenario", L.EKSPERIMEN + ["Keduanya"], default=eksp, required=True, key="st_eksp_semua")
        jalan = st.button("Jalankan semua model", icon=":material/play_arrow:", type="primary", key="st_jalan")
    st.caption("Menjalankan 10 model (atau 20 jika *Keduanya*) pada foto yang sama. Pertama kali agak lama karena model dimuat dulu.")

    if jalan:
        daftar = [(m, e) for m in L.MODEL for e in (L.EKSPERIMEN if eksp_semua == "Keduanya" else [eksp_semua])]
        baris, bar = [], st.progress(0.0, text="Memuat model...")
        for i, (m, e) in enumerate(daftar, 1):
            bar.progress(i / len(daftar), text=f"{m.label} [{e}]")
            kk, pp = L.prediksi(m.kunci, e, data)
            akur = hasil.query("kunci == @m.kunci and Eksperimen == @e")["Akurasi"].iloc[0]
            baris.append({"Model": m.label, "Pendekatan": m.kelompok, "Skenario": e, "Prediksi": KELAS[kk],
                          "Keyakinan": None if pp is None else float(pp.max()), "Akurasi uji model": akur,
                          **{f"P({c})": (None if pp is None else float(pp[j])) for j, c in enumerate(KELAS)}})
        bar.empty()
        st.session_state.st_banding = (L.sidik(data), pd.DataFrame(baris))

    banding = st.session_state.get("st_banding")
    if banding and banding[0] == L.sidik(data):
        dfb = banding[1]
        suara = dfb["Prediksi"].value_counts().reindex(KELAS, fill_value=0)
        T.kartu_kpi([dict(judul=f"Model memilih {c}", nilai=f"{suara[c]} / {len(dfb)}", ket=f"{T.persen_id(suara[c] / len(dfb), 0)} suara",
                          ikon=i, warna=w, persen=suara[c] / len(dfb))
                     for c, i, w in zip(KELAS, ["daun", "tetes", "api"], ["hijau", "oranye", "merah"])]
                    + [dict(judul="Suara terbanyak", nilai=suara.idxmax(), ket="keputusan mayoritas model", ikon="piala", warna="biru",
                            persen=suara.max() / len(dfb))])
        st.space("small")
        st.dataframe(
            dfb, hide_index=True, width="stretch",
            column_config={
                "Keyakinan": st.column_config.ProgressColumn("Keyakinan", min_value=0, max_value=1, format="percent"),
                "Akurasi uji model": st.column_config.NumberColumn(format="percent"),
                **{f"P({c})": st.column_config.NumberColumn(format="percent") for c in KELAS},
            },
        )
