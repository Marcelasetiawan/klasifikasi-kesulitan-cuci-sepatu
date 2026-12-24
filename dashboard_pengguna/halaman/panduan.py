import streamlit as st

from bantu import ui as U
from inti import layanan as L
from inti import tampilan as T

info, eksp = U.model_dipakai()
r = L.tabel_hasil().query("kunci == @info.kunci and Eksperimen == @eksp").iloc[0]
uji = L.ringkasan()["model"][f"{info.dasar} [{eksp}]"]

T.header("Panduan & tanya jawab", "Cara memotret sepatu agar hasilnya tepat, dan jawaban pertanyaan yang sering muncul")

st.markdown("#### Cara memotret sepatu")
T.langkah([
    ("Cahaya terang", "Foto di tempat terang atau dekat jendela. Hindari bayangan gelap menutupi sepatu."),
    ("Seluruh sepatu terlihat", "Pastikan sepasang sepatu masuk ke foto, tidak terpotong."),
    ("Latar polos", "Letakkan sepatu di lantai atau alas polos agar motif lantai tidak dianggap noda."),
    ("Bagian kotor terlihat", "Arahkan kamera ke bagian yang paling kotor, misalnya sol atau ujung depan."),
])

st.space("small")
st.markdown("#### Tanya jawab")
with st.expander("Bagaimana sistem menilai sepatuku?", expanded=True):
    st.markdown(
        "Sistem sudah belajar dari **900 foto sepatu** yang levelnya ditentukan mengikuti pricelist Republik Bersih. Dari situ sistem "
        "mengenali ciri sepatu Easy, Medium, dan Hard, seperti banyaknya noda, lumpur, dan warna yang kusam. Saat kamu mengunggah "
        "foto, sistem mencocokkan ciri itu dan memberi perkiraan level.")
with st.expander("Seberapa tepat hasilnya?"):
    st.markdown(
        f"Saat diuji dengan {T.angka_id(sum(map(sum, uji['confusion_matrix'])))} foto baru yang belum pernah dilihat sistem, "
        f"**sekitar {round(r['Akurasi'] * 10)} dari 10 sepatu** ditebak dengan level yang tepat ({T.persen_id(r['Akurasi'])}). "
        f"Kesalahan jauh, misalnya sepatu Easy dikira Hard, hanya terjadi pada {T.persen_id(r['Salah 2 level'])} foto.")
    st.markdown(f"- Easy: {T.persen_id(r['Akurasi Easy'])} tepat\n- Medium: {T.persen_id(r['Akurasi Medium'])} tepat\n"
                f"- Hard: {T.persen_id(r['Akurasi Hard'])} tepat")
    st.caption("Level Medium paling sulit ditebak karena kondisinya berada di antara Easy dan Hard.")
with st.expander("Apa arti \"sistem kurang yakin\"?"):
    st.markdown(
        f"Kalau keyakinan sistem di bawah {U.AMBANG:.0%}, ciri sepatumu mirip dengan dua level sekaligus. Hasilnya tetap ditampilkan "
        "sebagai perkiraan, tetapi petugas akan memastikan levelnya saat sepatu diterima. Kamu juga bisa mencoba foto ulang dengan "
        "cahaya lebih terang.")
with st.expander("Apakah hasil dari foto langsung menjadi harga akhir?"):
    st.markdown("Tidak. Hasil dari foto adalah **perkiraan awal** agar kamu punya gambaran paket. Level dan harga akhir tetap "
                "ditentukan petugas setelah melihat sepatu secara langsung.")
with st.expander("Apakah fotoku disimpan?"):
    st.markdown("Tidak. Foto hanya dipakai selama halaman ini dibuka untuk menghitung hasil. Daftar cucian juga hilang saat "
                "halaman ditutup, jadi unduh ringkasannya bila ingin disimpan.")
with st.expander("Foto apa yang bisa diunggah?"):
    st.markdown("Format JPG, PNG, HEIC (foto iPhone), dan WEBP, maksimal 25 MB per foto. Satu foto untuk satu pasang sepatu.")
