import html

import streamlit as st

from bantu import ui as U
from inti.model import KELAS
from inti.tampilan import tanggal_id

U.judul("Daftar [[cucian saya]]", "Sepatu yang sudah kamu cek. Tunjukkan notanya ke kakak petugas di outlet", "🧺")

daftar = U.daftar()

if not daftar:
    with st.container(border=True, key="kartu_pink_kosong_psn"):
        st.html(f'<div style="text-align:center;padding:1rem 0 .3rem"><div class="gelembung">Daftar cucianmu masih kosong.<br>'
                f'Yuk cek sepatu dulu!</div>{U.maskot("halo", 230)}</div>')
        with st.container(horizontal=True, horizontal_alignment="center"):
            st.page_link("halaman/cek_sepatu.py", label="Cek satu sepatu", icon=":material/photo_camera:")
            st.page_link("halaman/cek_banyak.py", label="Cek beberapa sepatu", icon=":material/photo_library:")
else:
    kiri, kanan = st.columns([0.6, 0.4], gap="large")
    with kiri:
        for i, x in enumerate(list(daftar)):
            with st.container(border=True, key=f"kartu_psn_{x['id']}"):
                a, b, c = st.columns([0.24, 0.58, 0.18], vertical_alignment="center")
                a.image(x["foto"], width="stretch")
                with b:
                    kata, _ = U.keyakinan_kata(x["yakin"])
                    st.html(f'<div class="catat"><b style="font-size:1.05rem">Sepatu {i + 1}</b> · {html.escape(U.nama_tampil(x["nama"]))}<br>'
                            f'{U.label_level(x["kelas"])}<br><small>Dicek pukul {x["waktu"]} · '
                            f'{"🤔 nanti dipastikan petugas" if x["cek"] else "😊 " + kata.lower()}</small></div>')
                if c.button("Hapus", icon=":material/delete:", key=f"hapus_{x['id']}", type="tertiary"):
                    daftar.remove(x)
                    st.rerun()

    with kanan:
        jumlah = {k: sum(x["kelas"] == k for x in daftar) for k in KELAS}
        nama = st.text_input("Nama kamu (opsional, ditulis di nota)", key="psn_nama", placeholder="mis. Rina")
        total = U.rupiah(U.total_harga(daftar))
        U.struk([(f"{jumlah[k]}x Paket {k}", U.rupiah(jumlah[k] * U.PAKET[k]["harga"])) for k in KELAS if jumlah[k]]
                + [("Perlu dicek petugas", f"{sum(x['cek'] for x in daftar)} psg")], total, nama)

        teks = "\n".join(
            ["REPUBLIK BERSIH - Cuci sepatu Malang", tanggal_id()] + ([f"a.n. {nama}"] if nama else []) + [""]
            + [f"{i}. {U.nama_tampil(x['nama'])}: Paket {x['kelas']} {U.harga(x['kelas'])}" + (" (dicek petugas)" if x["cek"] else "")
               for i, x in enumerate(daftar, 1)]
            + ["", f"Perkiraan total: {total}", "* perkiraan dari foto, harga akhir dipastikan petugas di outlet"])
        st.download_button("Unduh nota", teks, file_name="nota_cucian_republik_bersih.txt",
                           icon=":material/download:", type="primary", width="stretch")
        if st.button("Kosongkan daftar", icon=":material/delete_sweep:", width="stretch", key="psn_kosong"):
            daftar.clear()
            st.rerun()
