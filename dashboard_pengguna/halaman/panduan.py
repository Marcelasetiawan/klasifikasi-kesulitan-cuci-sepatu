import streamlit as st

from bantu import ui as U
from inti import layanan as L
from inti.tampilan import angka_id, persen_id

info, eksp = U.model_dipakai()
r = L.tabel_hasil().query("kunci == @info.kunci and Eksperimen == @eksp").iloc[0]
uji = L.ringkasan()["model"][f"{info.dasar} [{eksp}]"]

U.judul("Panduan & [[tanya jawab]]", "Cara memotret sepatu biar tebakannya tepat, plus jawaban pertanyaan yang sering muncul", "💬")

st.markdown("### Biar fotonya bagus")
U.langkah([
    ("☀️", "Cari tempat terang", "Dekat jendela atau lampu. Hindari bayangan gelap menutupi sepatu."),
    ("👟", "Masukkan seluruh sepatu", "Sepasang sepatu masuk ke foto, tidak terpotong."),
    ("🧻", "Pakai latar polos", "Taruh sepatu di lantai atau alas polos supaya motif lantai tidak dikira noda."),
    ("🔍", "Tunjukkan bagian kotor", "Arahkan kamera ke bagian yang paling kotor, misalnya sol atau ujung depan."),
])

st.space("medium")
st.markdown("### Tanya jawab")
with st.expander("Si Kiki itu siapa, dan bagaimana cara dia menebak?", expanded=True):
    st.markdown(
        "Si Kiki adalah sistem pengenal gambar yang sudah belajar dari **900 foto sepatu** yang levelnya ditentukan mengikuti "
        "pricelist Republik Bersih. Dari situ Si Kiki hafal ciri sepatu Easy, Medium, dan Hard, misalnya banyaknya noda, lumpur, "
        "dan warna yang kusam. Saat kamu mengunggah foto, Si Kiki mencocokkan ciri-ciri itu lalu memberi tebakan level.")
with st.expander("Seberapa tepat tebakannya?"):
    st.markdown(
        f"Waktu dites dengan {angka_id(sum(map(sum, uji['confusion_matrix'])))} foto baru yang belum pernah dilihat, "
        f"**sekitar {round(r['Akurasi'] * 10)} dari 10 sepatu** ditebak dengan level yang tepat. Salah jauh, misalnya sepatu Easy "
        f"dikira Hard, hanya terjadi pada {persen_id(r['Salah 2 level'])} foto.")
    st.markdown(f"- Easy: {persen_id(r['Akurasi Easy'], 0)} tepat\n- Medium: {persen_id(r['Akurasi Medium'], 0)} tepat\n"
                f"- Hard: {persen_id(r['Akurasi Hard'], 0)} tepat")
    st.caption("Medium paling susah ditebak karena kondisinya ada di antara Easy dan Hard.")
with st.expander("Kalau Si Kiki bilang \"agak ragu\", artinya apa?"):
    st.markdown(f"Artinya ciri sepatumu mirip dua level sekaligus (keyakinan di bawah {U.AMBANG:.0%}). Tebakannya tetap ditampilkan, "
                "tapi kakak petugas yang akan memastikan levelnya. Kamu juga bisa coba foto ulang di tempat yang lebih terang.")
with st.expander("Berapa harga tiap paket?"):
    st.markdown("\n".join(f"- **Paket {k}** ({p['judul']}): {U.harga(k)}" for k, p in U.PAKET.items()))
    st.caption("Harga dari foto adalah perkiraan. Harga akhir dipastikan petugas setelah melihat sepatu langsung.")
with st.expander("Apakah fotoku disimpan?"):
    st.markdown("Tidak. Foto hanya dipakai selama halaman ini dibuka. Daftar cucian juga hilang saat halaman ditutup, jadi "
                "unduh notanya kalau ingin disimpan.")
with st.expander("Foto apa saja yang bisa diunggah?"):
    st.markdown("JPG, PNG, HEIC (foto iPhone), dan WEBP, maksimal 25 MB per foto. Satu foto untuk satu pasang sepatu.")
