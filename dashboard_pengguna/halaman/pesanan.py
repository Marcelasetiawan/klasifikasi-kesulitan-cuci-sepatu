import html

import streamlit as st

from bantu import ui as U
from inti import tampilan as T
from inti.model import KELAS

T.header("Daftar cucian saya", "Sepatu yang sudah kamu cek. Tunjukkan ringkasannya ke petugas saat datang ke outlet")

daftar = U.daftar()

if not daftar:
    with st.container(border=True, height=320, vertical_alignment="center", horizontal_alignment="center", key="kartu_kosong_psn"):
        st.markdown(":material/shopping_bag: **Daftar cucian masih kosong**")
        st.caption("Cek sepatu dulu, lalu tekan *Tambahkan ke daftar cucian*.")
        with st.container(horizontal=True, horizontal_alignment="center"):
            st.page_link("halaman/cek_sepatu.py", label="Cek satu sepatu", icon=":material/photo_camera:")
            st.page_link("halaman/cek_banyak.py", label="Cek beberapa sepatu", icon=":material/photo_library:")
else:
    kiri, kanan = st.columns([0.62, 0.38], gap="medium")
    with kiri:
        for i, x in enumerate(list(daftar)):
            with st.container(border=True, key=f"kartu_psn_{x['id']}"):
                a, b, c = st.columns([0.22, 0.6, 0.18], vertical_alignment="center")
                a.image(x["foto"], width="stretch")
                with b:
                    st.markdown(f"**Sepatu {i + 1}** · {html.escape(U.nama_tampil(x['nama']))}")
                    st.badge(f"Paket {x['kelas']} · {U.PAKET[x['kelas']]['judul']}",
                             color={"Easy": "green", "Medium": "orange", "Hard": "red"}[x["kelas"]])
                    kata, _ = U.keyakinan_kata(x["yakin"])
                    st.caption(f"Dicek pukul {x['waktu']} · sistem {kata.lower()} ({x['yakin']:.0%})"
                               + (" · **akan dipastikan petugas**" if x["cek"] else ""))
                if c.button("Hapus", icon=":material/delete:", key=f"hapus_{x['id']}", type="tertiary"):
                    daftar.remove(x)
                    st.rerun()

    with kanan:
        with st.container(border=True, key="kartu_ringkas_psn"):
            st.markdown("**Ringkasan untuk petugas**")
            jumlah = {k: sum(x["kelas"] == k for x in daftar) for k in KELAS}
            baris = "".join(f'<div class="br"><span>Paket {k} ({html.escape(U.PAKET[k]["judul"])})</span><b>{jumlah[k]} pasang</b></div>'
                            for k in KELAS if jumlah[k])
            ragu = sum(x["cek"] for x in daftar)
            st.html(f'<div class="nota"><div class="br"><span>Tanggal</span><b>{T.tanggal_id()}</b></div>{baris}'
                    f'<div class="br"><span>Total</span><b>{len(daftar)} pasang</b></div>'
                    f'<div class="br"><span>Perlu dipastikan petugas</span><b>{ragu} pasang</b></div></div>')
            st.caption("Harga mengikuti pricelist di outlet. Level akhir ditentukan petugas setelah melihat sepatu langsung.")

            nama = st.text_input("Nama (opsional)", key="psn_nama", placeholder="Nama kamu")
            teks = "\n".join(
                [f"Daftar cucian Republik Bersih · {T.tanggal_id()}"] + ([f"Nama: {nama}"] if nama else []) + [""]
                + [f"{i}. {U.nama_tampil(x['nama'])}: Paket {x['kelas']} ({U.PAKET[x['kelas']]['judul']})"
                   + (" - dipastikan petugas" if x["cek"] else "") for i, x in enumerate(daftar, 1)]
                + ["", f"Total: {len(daftar)} pasang", "Catatan: hasil dari foto adalah perkiraan awal."])
            st.download_button("Unduh ringkasan (.txt)", teks, file_name="daftar_cucian_republik_bersih.txt",
                               icon=":material/download:", type="primary", width="stretch")
            if st.button("Kosongkan daftar", icon=":material/delete_sweep:", width="stretch", key="psn_kosong"):
                daftar.clear()
                st.rerun()
