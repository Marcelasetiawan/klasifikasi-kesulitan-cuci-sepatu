# Klasifikasi Tingkat Kesulitan Pembersihan Sepatu (Easy, Medium, Hard) Berbasis Citra

Studi kasus jasa cuci sepatu Republik Bersih, Malang.

Republik Bersih menentukan harga cuci sepatu dari tiga level kesulitan: Easy, Medium, dan Hard. Selama ini level ditentukan manual oleh petugas, sehingga hasilnya bisa berbeda antar petugas dan lambat saat antrean ramai. Proyek ini membangun model klasifikasi citra yang memperkirakan level kesulitan pembersihan dari foto sepatu, lalu menyajikannya dalam dashboard yang bisa dipakai petugas.

**Penulis:** Marcela Setiawan, Amalia Dinda A, Fardita Bilbiana Eka Saputeri<br>
**Program Studi:** Informatika, Fakultas Teknik, Universitas Muhammadiyah Malang<br>
**Dosen pengampu:** Setio Basuki, MT., Ph.D.

> **Dashboard online:** https://ml-klasifikasi-kesulitan-cuci-sepatu.streamlit.app/

---

## Daftar isi

- [Poster](#poster)
- [Ringkasan hasil](#ringkasan-hasil)
- [Dataset](#dataset)
- [Metode](#metode)
- [Dashboard](#dashboard)
- [Cara memakai dashboard](#cara-memakai-dashboard)
- [Menjalankan di komputer sendiri](#menjalankan-di-komputer-sendiri)
- [Isi repositori](#isi-repositori)
- [Referensi](#referensi)

---

## Poster

![Poster Klasifikasi Tingkat Kesulitan Pembersihan Sepatu](Poster%20-%20Klasifikasi%20tingkat%20kesulitan%20pembersihan%20sepatu.png)

Poster berukuran A0 portrait (841 × 1189 mm) dan berisi:

| Bagian | Isi |
|---|---|
| Latar Belakang | Masalah penentuan level secara manual di Republik Bersih dan tujuan penelitian |
| Dataset | 900 foto (300 per kelas), pembagian 70/15/15, dan tabel jumlah data per kelas |
| Preprocessing & Augmentasi | Lima tahap preprocessing (decode HEIF/MPO, koreksi EXIF, resize, grayscale + blur, GrabCut) dan contoh augmentasi |
| Metode | Alur penelitian dari foto sampai evaluasi: 10 model × 2 skenario = 20 eksperimen |
| Empat Pendekatan Model | Fitur + SVM, CNN dari nol, transfer learning, dan LoRA DINOv2 |
| Visualisasi Tiap Model | Fitur 1–5 per kelas, Grad-CAM/attention 10 model pada kelas Medium, dan contoh salah klasifikasi |
| Hasil Tiap Model | Grafik akurasi uji Original vs Augmented dan tabel F1-macro uji serta validasi |
| Model Terbaik | Angka utama, confusion matrix, akurasi per kelas, dan Grad-CAM EfficientNet-B0 |
| Kesimpulan | Temuan utama penelitian |

---

## Ringkasan hasil

Model terbaik dipilih berdasarkan F1-macro data validasi, lalu diuji pada 135 citra uji yang tidak pernah dipakai saat pelatihan.

| | EfficientNet-B0 (Augmented) |
|---|---|
| F1-macro validasi | 0,852 |
| Akurasi uji | 80,7% |
| F1-macro uji | 0,803 |
| Salah dua level (Easy ↔ Hard) | 4,4% |

Akurasi uji seluruh model:

| Pendekatan | Model | Original | Augmented |
|---|---|---|---|
| I. Fitur + SVM | Fitur 1: Sobel | 50,4% | 50,4% |
| | Fitur 2: Sobel + Canny + Laplacian | 53,3% | 56,3% |
| | Fitur 3: Fitur 2 + warna | 61,5% | 62,2% |
| | Fitur 4: klasik ditingkatkan (GrabCut) | 86,7% | 82,2% |
| | Fitur 5: embedding DINOv2 | 85,9% | 85,9% |
| II. CNN | CNN dari nol | 65,2% | 74,1% |
| III. Transfer learning | ResNet-50 | 85,2% | 78,5% |
| | MobileNetV3-Large | 79,3% | 77,0% |
| | EfficientNet-B0 | 77,0% | 80,7% |
| IV. LoRA | LoRA DINOv2 | 80,0% | 82,2% |

Temuan utama:

- Augmentasi menaikkan akurasi 5 model, menurunkan 3, dan 2 tetap. Kenaikan terbesar terjadi pada CNN dari nol (+8,9 poin).
- Memisahkan sepatu dari latar dengan GrabCut menaikkan fitur klasik dari 61,5% (Fitur 3) menjadi 86,7% (Fitur 4).
- LoRA mencapai 82,2% dengan hanya 297.219 parameter yang dilatih (1,33% dari 22,36 juta).
- Medium adalah kelas paling sulit (akurasi 65,9% pada model terbaik), karena kondisinya berada di antara Easy dan Hard.

---

## Dataset

- 900 foto sepatu yang diambil sendiri dengan kamera smartphone, dengan variasi warna, jenis sepatu, sudut, latar, dan pencahayaan.
- Label mengikuti pricelist Republik Bersih: `0Easy`, `1Medium`, `2Hard`, masing-masing 300 foto.
- Format asli: 853 JPEG, 24 MPO, 23 HEIF. Tidak ada file rusak maupun duplikat.

| Subset | Easy | Medium | Hard | Total |
|---|---|---|---|---|
| Latih (Original) | 209 | 211 | 210 | 630 |
| Latih (Augmented) | 418 | 422 | 420 | 1.260 |
| Validasi | 45 | 45 | 45 | 135 |
| Uji | 46 | 44 | 45 | 135 |

Data dibagi dengan StratifiedGroupKFold (seed 42) sebelum augmentasi, sehingga salinan augmentasi tidak mungkin masuk ke data validasi atau uji. Metode ini menjaga proporsi kelas tetapi tidak menjamin jumlah yang persis sama, sehingga data uji berisi 46/44/45 foto.

---

## Metode

1. **Preprocessing:** decode HEIF/MPO, koreksi orientasi EXIF, resize ke 224 × 224 (deep learning) dan 256 × 256 (fitur klasik), grayscale + blur, serta segmentasi sepatu dengan GrabCut untuk Fitur 4.
2. **Augmentasi:** hanya pada data latih, berupa flip horizontal, rotasi ±15° + zoom, perspektif, dan Gaussian noise. Setiap foto latih mendapat satu salinan.
3. **Pelatihan:** sepuluh model dari empat pendekatan, masing-masing dilatih dengan data Original dan data Augmented:
   - **I. Fitur + SVM:** lima set fitur (Sobel; Sobel + Canny + Laplacian; ditambah warna HSV/Lab; GrabCut + Sobel kanal a*/b* + Gabor + LBP; embedding DINOv2) yang diklasifikasikan SVM dengan GridSearchCV.
   - **II. CNN dari nol:** lima konfigurasi hyper-parameter (K1–K5). Konfigurasi terbaik K2: learning rate 0,0003, dropout 0,4, batch 32, weight decay 0,0001.
   - **III. Transfer learning:** ResNet-50, MobileNetV3-Large, dan EfficientNet-B0 pra-latih ImageNet yang di-fine-tune.
   - **IV. LoRA:** adaptasi low-rank pada DINOv2-small.
4. **Evaluasi:** akurasi, precision, recall, F1-macro, confusion matrix, persentase salah dua level, Grad-CAM, dan attention map.

---

## Dashboard

Dashboard dibuat dengan Streamlit dan menjalankan semua 20 model hasil pelatihan di Google Colab. Hasil prediksinya sama dengan hasil di Colab; batch test pada 135 foto uji dengan model terbaik memberikan akurasi 80,74%.

Coba langsung di **https://ml-klasifikasi-kesulitan-cuci-sepatu.streamlit.app/**. Kalau aplikasi sedang tidur karena lama tidak dibuka, klik tombol untuk membangunkannya dan tunggu sebentar.

| Halaman | Isi |
|---|---|
| Dashboard | Ringkasan dataset, model, akurasi tertinggi, dan alur kerja sistem |
| Single test | Uji satu foto dan lihat kelas, keyakinan, probabilitas, serta peta perhatian model |
| Batch test | Uji banyak foto sekaligus dengan beberapa model, lalu unduh hasilnya sebagai CSV |
| Model yang dipakai | Penjelasan setiap model, input yang dipakai, dan hasil Original vs Augmented |
| Performa model | Grafik dan tabel metrik semua model, confusion matrix, dan kinerja per kelas |
| Original vs augmented | Pengaruh augmentasi terhadap setiap model |
| Dataset & proses | Pembagian data, tuning CNN, dan galeri visualisasi setiap tahap pengolahan |

![Halaman Dashboard](docs/dashboard_beranda.png)

---

## Cara memakai dashboard

### Single test

![Single test](docs/dashboard_single_test.png)

1. Buka menu **Single test**.
2. Pilih sumber foto:
   - **Unggah:** pilih satu foto sepatu (JPG, PNG, HEIC, atau WEBP).
   - **Kamera:** ambil foto langsung dari kamera.
   - **Contoh dataset:** pilih foto dari dataset. Gunakan subset **Uji (135)** agar hasilnya jujur, karena foto latih dan validasi sudah pernah dilihat model.
3. Di bagian **Pilih model**, tentukan pendekatan, model, dan skenario data latih (Original atau Augmented). Bawaannya adalah model terbaik, EfficientNet-B0 Augmented.
4. Atur **ambang keyakinan** bila perlu (bawaan 70%).
5. Hasil muncul di sebelah kanan:
   - Tingkat kesulitan dan rekomendasi paket.
   - Keyakinan model serta akurasi uji dan F1 validasi model yang dipakai.
   - Kalau keyakinan di bawah ambang, prediksi ditandai **perlu cek petugas**.
   - Aktifkan **Tampilkan peta perhatian** untuk melihat bagian foto yang diperhatikan model (Grad-CAM atau attention).
6. Tombol **Jalankan semua model** di bagian bawah membandingkan prediksi semua model pada foto yang sama.

### Batch test

![Batch test](docs/dashboard_batch_test.png)

1. Buka menu **Batch test**.
2. Pilih kumpulan foto:
   - **Unggah banyak foto:** pilih beberapa foto sekaligus. Kalau nama file diawali `Easy_`, `Medium_`, atau `Hard_`, label aktualnya dibaca dari nama file sehingga akurasi bisa dihitung.
   - **Dari dataset:** pilih subset (misalnya **Uji (135)**) dan kelas yang ingin diuji.
3. Pilih hingga empat model dan skenario data latih (Original, Augmented, atau keduanya).
4. Klik **Jalankan batch test**.
5. Hasil yang ditampilkan:
   - Ringkasan per model, termasuk perbandingan dengan akurasi di Colab.
   - Confusion matrix dan akurasi per kelas.
   - Contoh foto yang salah ditebak.
   - Tabel per foto yang bisa difilter (Semua, Salah, Cek petugas).
   - Tombol **Unduh semua hasil (CSV)**.

### Contoh data

Folder [`contoh_data/`](contoh_data) berisi foto untuk mencoba dashboard tanpa harus mencari foto sendiri:

- `contoh_data/single_test/`: 9 foto (3 per kelas) untuk single test.
- `contoh_data/batch_test/`: 30 foto (10 per kelas) untuk batch test. Nama file sudah diawali label kelas, jadi akurasinya langsung terhitung.

### Performa model

![Performa model](docs/dashboard_performa.png)

Halaman **Performa model** menampilkan metrik semua model. Gunakan pilihan **Kelompok**, **Eksperimen**, dan **Metrik** untuk memfilter grafik, lalu pilih satu model di bagian **Detail model** untuk melihat confusion matrix dan kinerjanya per kelas.

---

## Menjalankan di komputer sendiri

Butuh Python 3.10.

```bash
git clone https://github.com/Marcelasetiawan/klasifikasi-kesulitan-cuci-sepatu.git
cd klasifikasi-kesulitan-cuci-sepatu

python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # Linux / macOS

pip install -r dashboard/requirements.txt
streamlit run dashboard/streamlit_app.py
```

Buka http://localhost:8501 di browser. Saat pertama kali memakai model berbasis DINOv2 (Fitur 5 dan LoRA), bobot `facebook/dinov2-small` diunduh otomatis dari Hugging Face, jadi perlu koneksi internet.

---

## Isi repositori

```
├── Klasifikasi_Kesulitan_Cuci_Sepatu.ipynb        notebook Google Colab lengkap
├── Laporan_Tugas_Klasifikasi_Kesulitan_Cuci_Sepatu.docx
├── Poster - Klasifikasi tingkat kesulitan pembersihan sepatu.png
├── dashboard/                                     dashboard Streamlit
│   ├── streamlit_app.py                           file utama
│   ├── app_pages/                                 halaman-halaman dashboard
│   ├── inti/                                      preprocessing, pemuatan model, tampilan
│   └── requirements.txt
├── Hasil_Sepatu_ML_colab/                         hasil dari Colab
│   ├── model/                                     20 model terlatih (.joblib, .pt, adapter LoRA)
│   ├── gambar/                                    grafik dan visualisasi
│   └── *.csv, ringkasan_hasil.json                tabel hasil dan pembagian data
├── Dataset_Sepatu_Drive/                          900 foto (0Easy, 1Medium, 2Hard)
├── contoh_data/                                   foto contoh untuk single dan batch test
└── docs/                                          screenshot untuk README
```

---

## Referensi

1. He, K., dkk. (2016). Deep Residual Learning for Image Recognition. CVPR.
2. Howard, A., dkk. (2019). Searching for MobileNetV3. ICCV.
3. Tan, M., & Le, Q. V. (2019). EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks. ICML.
4. Oquab, M., dkk. (2023). DINOv2: Learning Robust Visual Features without Supervision. arXiv:2304.07193.
5. Hu, E. J., dkk. (2021). LoRA: Low-Rank Adaptation of Large Language Models. arXiv:2106.09685.
6. Cortes, C., & Vapnik, V. (1995). Support-Vector Networks. Machine Learning, 20(3).

Kontak: marcelasetiawan@webmail.umm.ac.id
