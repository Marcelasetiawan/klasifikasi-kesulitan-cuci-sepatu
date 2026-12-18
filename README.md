# Klasifikasi Tingkat Kesulitan Pembersihan Sepatu (Easy, Medium, Hard) Berbasis Citra

Studi kasus jasa cuci sepatu Republik Bersih, Malang.

Republik Bersih menentukan harga cuci sepatu dari tiga level kesulitan: Easy, Medium, dan Hard. Selama ini level ditentukan manual oleh petugas, sehingga hasilnya bisa berbeda antar petugas dan lambat saat antrean ramai. Proyek ini membangun model klasifikasi citra yang memperkirakan level kesulitan pembersihan dari foto sepatu, lalu menyajikannya dalam dashboard yang bisa dipakai petugas.

> **Dashboard online:** https://ml-klasifikasi-kesulitan-cuci-sepatu.streamlit.app/

---

## Daftar isi

- [Poster](#poster)
- [Ringkasan hasil](#ringkasan-hasil)
- [Dataset](#dataset)
- [Metode](#metode)
- [Dashboard](#dashboard)
- [Isi dashboard per menu](#isi-dashboard-per-menu)
- [Menjalankan di komputer sendiri](#menjalankan-di-komputer-sendiri)
- [Isi repositori](#isi-repositori)
- [Referensi](#referensi)

---

## Poster

![Poster A0 Klasifikasi Tingkat Kesulitan Pembersihan Sepatu](Poster%20A0%20%C2%B7%20Klasifikasi%20tingkat%20kesulitan%20pembersihan%20sepatu.png)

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
| I. Fitur + SVM | Fitur 1: Sobel | 48,9% | 50,4% |
| | Fitur 2: Sobel + Canny + Laplacian | 53,3% | 56,3% |
| | Fitur 3: Fitur 2 + warna | 61,5% | 61,5% |
| | Fitur 4: klasik ditingkatkan (GrabCut) | 87,4% | 81,5% |
| | Fitur 5: embedding DINOv2 | 84,4% | 85,9% |
| II. CNN | CNN dari nol | 65,2% | 64,4% |
| III. Transfer learning | ResNet-50 | 84,4% | 79,3% |
| | MobileNetV3-Large | 79,3% | 77,0% |
| | EfficientNet-B0 | 76,3% | 80,7% |
| IV. LoRA | LoRA DINOv2 | 80,0% | 83,7% |

Temuan utama:

- Augmentasi menaikkan akurasi 5 model, menurunkan 4, dan 1 tetap. Kenaikan terbesar terjadi pada EfficientNet-B0 (+4,4 poin), penurunan terbesar pada Fitur 4 (−5,9 poin).
- Memisahkan sepatu dari latar dengan GrabCut menaikkan fitur klasik dari 61,5% (Fitur 3) menjadi 87,4% (Fitur 4).
- LoRA mencapai 83,7% dengan hanya 297.219 parameter yang dilatih (1,33% dari 22,36 juta).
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
   - **II. CNN dari nol:** lima konfigurasi hyper-parameter (K1–K5). Konfigurasi terbaik K1: learning rate 0,001, dropout 0,4, batch 32, weight decay 0,0001.
   - **III. Transfer learning:** ResNet-50, MobileNetV3-Large, dan EfficientNet-B0 pra-latih ImageNet yang di-fine-tune.
   - **IV. LoRA:** adaptasi low-rank pada DINOv2-small.
4. **Evaluasi:** akurasi, precision, recall, F1-macro, confusion matrix, persentase salah dua level, Grad-CAM, dan attention map.

---

## Dashboard

Dashboard dibuat dengan Streamlit dan menjalankan semua 20 model hasil pelatihan di Google Colab. Hasil prediksinya sama dengan hasil di Colab; batch test pada 135 foto uji dengan model terbaik memberikan akurasi 80,74%.

Coba langsung di **https://ml-klasifikasi-kesulitan-cuci-sepatu.streamlit.app/**. Kalau aplikasi sedang tidur karena lama tidak dibuka, klik tombol untuk membangunkannya dan tunggu sebentar.

Dashboard punya tujuh menu di sidebar, dikelompokkan menjadi Utama, Pengujian, Model, dan Data. Isi setiap menu dijelaskan di bagian berikut.

---

## Isi dashboard per menu

### 1. Dashboard

Halaman pertama saat aplikasi dibuka. Bagian atas berisi judul penelitian, ringkasan angka (900 foto berlabel, 10 model × 2 skenario, akurasi uji terbaik 80,7%), dan emblem laundry sepatu. Di bawahnya ada kartu jumlah foto per kelas, jumlah data latih Augmented, dan jumlah model yang dilatih.

![Menu Dashboard](docs/menu_1_dashboard.png)

Kalau digulir ke bawah, terlihat model terbaik (EfficientNet-B0 Augmented), grafik pembagian data 70/15/15, 10 hasil akurasi uji tertinggi dari 20 eksperimen, dan lima langkah cara kerja sistem.

![Menu Dashboard, bagian bawah](docs/menu_1_dashboard_2.png)

### 2. Single test

Menguji satu foto sepatu.

1. Pilih sumber foto:
   - **Unggah:** pilih satu foto sepatu (JPG, PNG, HEIC, atau WEBP).
   - **Kamera:** ambil foto langsung dari kamera.
   - **Contoh dataset:** pilih foto dari dataset. Gunakan subset **Uji (135)** agar hasilnya jujur, karena foto latih dan validasi sudah pernah dilihat model.
2. Di bagian **Pilih model**, tentukan pendekatan, model, dan skenario data latih (Original atau Augmented). Bawaannya adalah model terbaik, EfficientNet-B0 Augmented.
3. Atur **ambang keyakinan** bila perlu (bawaan 70%).

Hasilnya muncul di sebelah kanan: tingkat kesulitan dan rekomendasi paket, keyakinan model, akurasi uji dan F1 validasi model yang dipakai, serta grafik probabilitas tiap kelas. Kalau keyakinan di bawah ambang, prediksi ditandai **perlu cek petugas**.

![Menu Single test](docs/menu_2_single_test.png)

Aktifkan **Tampilkan peta perhatian** untuk melihat bagian foto yang diperhatikan model (Grad-CAM untuk CNN, attention untuk LoRA). Warna merah berarti bagian yang paling berpengaruh pada keputusan model. Tombol **Jalankan semua model** di bagian bawah membandingkan prediksi semua model pada foto yang sama.

![Menu Single test, peta perhatian](docs/menu_2_single_test_2.png)

### 3. Batch test

Menguji banyak foto sekaligus.

1. Pilih kumpulan foto:
   - **Unggah banyak foto:** pilih beberapa foto sekaligus. Kalau nama file diawali `Easy_`, `Medium_`, atau `Hard_`, label aktualnya dibaca dari nama file sehingga akurasi bisa dihitung.
   - **Dari dataset:** pilih subset (misalnya **Uji (135)**) dan kelas yang ingin diuji.
2. Pilih hingga empat model dan skenario data latih (Original, Augmented, atau keduanya).
3. Klik **Jalankan batch test**.

Ringkasan per model menampilkan jumlah prediksi tiap kelas, jumlah foto yang perlu dicek petugas, dan akurasi batch yang dibandingkan dengan akurasi di Colab. Pada contoh di bawah, EfficientNet-B0 Augmented mendapat 80,74% pada 135 foto uji, sama persis dengan hasil di Colab. Hasil lengkap bisa diunduh lewat tombol **Unduh semua hasil (CSV)**.

![Menu Batch test](docs/menu_3_batch_test.png)

Di bawahnya ada kartu ringkasan, confusion matrix, akurasi per kelas, contoh foto yang salah ditebak, dan tabel per foto yang bisa difilter (Semua, Salah, Cek petugas).

![Menu Batch test, detail hasil](docs/menu_3_batch_test_2.png)

### 4. Model yang dipakai

Menjelaskan sepuluh model dari empat pendekatan: I. Fitur + SVM (5 model), II. CNN dari nol (1 model), III. Transfer learning (3 model), dan IV. LoRA (1 model), serta perbedaan skenario Original dan Augmented.

![Menu Model yang dipakai](docs/menu_4_model_dipakai.png)

Setiap model punya kartu berisi cara kerjanya, input yang dipakai, serta akurasi uji, F1 uji, dan F1 validasi untuk kedua skenario.

![Menu Model yang dipakai, kartu model](docs/menu_4_model_dipakai_2.png)

### 5. Performa model

Bagian atas menampilkan angka model terbaik: akurasi uji 80,7%, F1-macro uji 0,803, F1 validasi 0,852, dan salah dua level (Easy ↔ Hard) 4,4%. Grafik akurasi semua model bisa difilter dengan pilihan **Kelompok**, **Eksperimen**, dan **Metrik**.

![Menu Performa model](docs/menu_5_performa.png)

Tabel peringkat mengurutkan 20 eksperimen berdasarkan F1 validasi. Di bagian **Detail model**, pilih satu model untuk melihat confusion matrix dan kinerjanya per kelas.

![Menu Performa model, tabel peringkat](docs/menu_5_performa_2.png)

### 6. Original vs augmented

Membandingkan hasil setiap model saat dilatih dengan 630 foto asli (Original) dan 1.260 foto (asli + salinan augmentasi). Grafik menunjukkan perubahan akurasi uji: hijau berarti naik, merah berarti turun. Ringkasannya, augmentasi menaikkan akurasi 5 model, menurunkan 4 model, dan 1 model tetap.

![Menu Original vs augmented](docs/menu_6_original_vs_augmented.png)

### 7. Dataset & proses

Berisi ringkasan dataset (900 foto, 300 per kelas, format asli, tanpa duplikat), grafik pembagian data, dan tabel hyper-parameter lima konfigurasi CNN.

![Menu Dataset & proses](docs/menu_7_dataset.png)

Bagian **Galeri visualisasi** menampilkan gambar dari setiap tahap pengolahan di notebook: akuisisi, preprocessing, fitur, pelatihan, evaluasi, dan interpretasi. Contohnya visualisasi Fitur 1–5 pada contoh foto tiap kelas dan hasil filter Sobel, Canny, serta Laplacian.

![Menu Dataset & proses, galeri visualisasi](docs/menu_7_dataset_2.png)

### Contoh data

Folder [`contoh_data/`](contoh_data) berisi foto untuk mencoba dashboard tanpa harus mencari foto sendiri:

- `contoh_data/single_test/`: 9 foto (3 per kelas) untuk single test.
- `contoh_data/batch_test/`: 30 foto (10 per kelas) untuk batch test. Nama file sudah diawali label kelas, jadi akurasinya langsung terhitung.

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
├── Klasifikasi_Kesulitan_Cuci_Sepatu_colab_fix.ipynb   notebook Google Colab lengkap
├── Laporan_Tugas_Klasifikasi_Kesulitan_Cuci_Sepatu.docx
├── Poster A0 · Klasifikasi tingkat kesulitan pembersihan sepatu.png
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
