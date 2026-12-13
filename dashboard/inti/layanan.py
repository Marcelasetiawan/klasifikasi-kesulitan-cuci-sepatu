"""Katalog model, pemuatan (cache), prediksi, dan data ringkasan hasil Colab untuk dashboard."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

import numpy as np
import pandas as pd
import streamlit as st

from inti import model as M

EKSPERIMEN = ["Original", "Augmented"]
WARNA_KELAS = {"Easy": "#4E8A5B", "Medium": "#D9A441", "Hard": "#B3263A"}   # sama dengan poster
WARNA_EKSP = {"Original": "#A9A19F", "Augmented": "#7A1C2B"}   # abu = Original, marun = Augmented (poster)
KRITERIA = {
    "Easy": "Sepatu bersih atau kotor biasa (debu, noda kecil).",
    "Medium": "Sepatu kotor berlumpur atau bernoda sedikit; butuh pembersihan lebih teliti.",
    "Hard": "Sepatu kotor berlumpur atau bernoda luas; butuh pembersihan intensif.",
}


@dataclass(frozen=True)
class InfoModel:
    kunci: str          # dasar nama file model
    label: str          # nama tampilan
    kelompok: str       # I-IV sesuai laporan
    jenis: str          # svm | dino | cnn | tl | lora
    dasar: str          # nama model di ringkasan_hasil.json

    @property
    def punya_peta(self) -> bool:
        return self.jenis in ("cnn", "tl", "lora")


MODEL = [
    InfoModel("fitur1_sobel_svm", "Fitur 1: Sobel + SVM", "I. Fitur + SVM", "svm", "Klasik: Sobel"),
    InfoModel("fitur2_baseline_svm", "Fitur 2: Sobel + Canny + Laplacian + SVM", "I. Fitur + SVM", "svm", "Klasik: Sobel + Canny + Laplacian"),
    InfoModel("fitur3_warna_svm", "Fitur 3: Fitur 2 + Warna + SVM", "I. Fitur + SVM", "svm", "Klasik: Sobel + Canny + Laplacian + Warna"),
    InfoModel("fitur4_ditingkatkan_svm", "Fitur 4: Klasik ditingkatkan + SVM", "I. Fitur + SVM", "svm", "Klasik: Klasik ditingkatkan"),
    InfoModel("fitur5_dinov2_svm", "Fitur 5: Embedding DINOv2 + SVM", "I. Fitur + SVM", "dino", "Transfer Learning (DINOv2 beku + SVM)"),
    InfoModel("cnn_scratch", "CNN dari nol", "II. Deep learning", "cnn", "Deep Learning (CNN)"),
    InfoModel("resnet50", "ResNet-50", "III. Transfer learning", "tl", "Transfer Learning (ResNet-50)"),
    InfoModel("mobilenetv3", "MobileNetV3-Large", "III. Transfer learning", "tl", "Transfer Learning (MobileNetV3)"),
    InfoModel("efficientnetb0", "EfficientNet-B0", "III. Transfer learning", "tl", "Transfer Learning (EfficientNet-B0)"),
    InfoModel("lora", "LoRA DINOv2", "IV. LoRA", "lora", "LoRA (DINOv2)"),
]
MODEL_BY_KUNCI = {m.kunci: m for m in MODEL}

# penjelasan singkat setiap model untuk halaman "Model yang dipakai"
DESKRIPSI = {
    "fitur1_sobel_svm": dict(
        ringkas="Fitur tepi Sobel + SVM",
        cara="Foto diubah ke abu-abu 256 × 256 lalu dihaluskan. Filter Sobel menghitung kekuatan tepi, lalu statistiknya "
             "per grid 8 × 8 dan histogram arah tepi menjadi vektor fitur. SVM (kernel RBF, GridSearchCV) mengklasifikasikan vektor itu.",
        input="Citra abu-abu 256 × 256"),
    "fitur2_baseline_svm": dict(
        ringkas="Sobel + Canny + Laplacian + SVM (baseline)",
        cara="Menambah peta tepi Canny dan Laplacian ke fitur Sobel, sehingga garis tepi dan tekstur halus (bintik noda) ikut terhitung. "
             "Model ini dijadikan baseline pendekatan klasik.",
        input="Citra abu-abu 256 × 256"),
    "fitur3_warna_svm": dict(
        ringkas="Fitur 2 + statistik warna + SVM",
        cara="Fitur tepi Fitur 2 ditambah statistik warna HSV dan Lab, karena kotoran dan lumpur biasanya mengubah warna sepatu "
             "menjadi lebih gelap atau kecokelatan.",
        input="Citra RGB 256 × 256"),
    "fitur4_ditingkatkan_svm": dict(
        ringkas="Fitur klasik ditingkatkan + SVM",
        cara="Area sepatu dipisahkan dari latar dengan GrabCut, lalu fitur dihitung hanya di area sepatu: tepi abu-abu, tepi kanal warna "
             "(a*, b*), tekstur (Gabor dan LBP), serta warna area sepatu. Dengan begitu garis lantai tidak ikut dihitung.",
        input="Citra RGB 256 × 256 + topeng sepatu"),
    "fitur5_dinov2_svm": dict(
        ringkas="Embedding DINOv2 (beku) + SVM",
        cara="Foto dimasukkan ke DINOv2-small yang sudah dilatih pada jutaan gambar. Vektor embedding 768 dimensi (token CLS + rata-rata "
             "patch) dipakai sebagai fitur untuk SVM. Bobot DINOv2 tidak diubah sama sekali.",
        input="Tensor RGB 224 × 224"),
    "cnn_scratch": dict(
        ringkas="CNN dari nol + hyper-parameter configuration",
        cara="CNN 4 blok konvolusi (32-64-128-256 filter, BatchNorm, ReLU, MaxPool) dilatih dari bobot acak. Lima konfigurasi "
             "hyper-parameter (K1–K5) dicoba, dan konfigurasi terbaik pada data validasi dipakai untuk pelatihan penuh.",
        input="Tensor RGB 224 × 224"),
    "resnet50": dict(
        ringkas="Transfer learning ResNet-50",
        cara="ResNet-50 pra-latih ImageNet. Fase 1 hanya melatih lapisan klasifikasi baru, fase 2 membuka blok terakhir "
             "(fine-tuning) dengan learning rate kecil.",
        input="Tensor RGB 224 × 224"),
    "mobilenetv3": dict(
        ringkas="Transfer learning MobileNetV3-Large",
        cara="MobileNetV3-Large pra-latih ImageNet, arsitektur ringan untuk perangkat seluler. Dilatih dengan dua fase yang sama "
             "seperti ResNet-50.",
        input="Tensor RGB 224 × 224"),
    "efficientnetb0": dict(
        ringkas="Transfer learning EfficientNet-B0",
        cara="EfficientNet-B0 pra-latih ImageNet yang menyeimbangkan kedalaman, lebar, dan resolusi jaringan. Dilatih dua fase "
             "(classifier lalu fine-tuning).",
        input="Tensor RGB 224 × 224"),
    "lora": dict(
        ringkas="LoRA pada DINOv2-small",
        cara="Adapter Low-Rank Adaptation disisipkan pada proyeksi query dan value di setiap lapisan attention DINOv2-small. "
             "Bobot asli dibekukan, yang dilatih hanya adapter dan classifier (sekitar 1,3% parameter).",
        input="Tensor RGB 224 × 224"),
}
TINT_KELOMPOK = {"I. Fitur + SVM": "biru", "II. Deep learning": "oranye", "III. Transfer learning": "hijau", "IV. LoRA": "ungu"}
WARNA_KELOMPOK = {"I. Fitur + SVM": "#4A5568", "II. Deep learning": "#7A1C2B", "III. Transfer learning": "#C9932B", "IV. LoRA": "#C0687A"}


# ---------------------------------------------------------------- data hasil Colab
@st.cache_data
def ringkasan() -> dict:
    return json.loads((M.HASIL_DIR / "ringkasan_hasil.json").read_text(encoding="utf-8"))


def model_terbaik() -> tuple[InfoModel, str]:
    nama = ringkasan()["model_terbaik"]
    info = next(m for m in MODEL if nama.startswith(m.dasar))
    return info, ("Augmented" if "[Augmented]" in nama else "Original")


@st.cache_data
def tabel_hasil() -> pd.DataFrame:
    """Satu baris per model x eksperimen, berisi metrik data uji & validasi."""
    R = ringkasan()
    baris = []
    for m in MODEL:
        for e in EKSPERIMEN:
            h = R["model"][f"{m.dasar} [{e}]"]
            baris.append({
                "kunci": m.kunci, "Model": m.label, "Kelompok": m.kelompok, "Eksperimen": e,
                "Akurasi": h["akurasi"], "Precision": h["precision"], "Recall": h["recall"], "F1-macro": h["f1_macro"],
                "F1 validasi": h["val_f1"], "Salah 2 level": h["fatal_easy_hard"], "Under-estimate": h["under_estimate"],
                "Over-estimate": h["over_estimate"], "Parameter dilatih": h["param_dilatih"], "Epoch": h["epoch"],
                "Waktu latih (s)": h["waktu_latih_s"], "Inferensi (ms)": h["inferensi_ms"],
                **{f"F1 {k}": h["f1_per_kelas"][k] for k in M.KELAS},
                **{f"Akurasi {k}": R["akurasi_per_kelas"][f"{m.dasar} [{e}]"][k] for k in M.KELAS},
            })
    return pd.DataFrame(baris)


def confusion(kunci: str, eksp: str) -> list[list[int]]:
    return ringkasan()["model"][f"{MODEL_BY_KUNCI[kunci].dasar} [{eksp}]"]["confusion_matrix"]


@st.cache_data
def split_dataset() -> pd.DataFrame:
    return pd.read_csv(M.HASIL_DIR / "split_dataset.csv")


# ---------------------------------------------------------------- pemuatan model (sekali per proses server)
@st.cache_resource(show_spinner="Memuat model...", max_entries=24)
def ambil_model(kunci: str, eksp: str):
    info = MODEL_BY_KUNCI[kunci]
    e = eksp.lower()
    if info.jenis in ("svm", "dino"):
        return M.muat_svm(f"{kunci}_{e}.joblib")
    if info.jenis == "cnn":
        return M.muat_cnn(e)
    if info.jenis == "tl":
        return M.muat_tl(kunci, e)
    return M.muat_lora(e)


@st.cache_resource(show_spinner="Memuat DINOv2...")
def ambil_dino():
    return M.muat_dino()


# ---------------------------------------------------------------- citra & fitur (cache per foto)
def sidik(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


@st.cache_data(max_entries=32, show_spinner=False)
def siapkan_citra(data: bytes) -> tuple[np.ndarray, np.ndarray]:
    return M.preprocess(M.baca_rgb(data))


@st.cache_data(max_entries=32, show_spinner="Menghitung fitur filter & segmentasi GrabCut...")
def fitur_klasik(data: bytes) -> tuple[dict, np.ndarray]:
    _, kls = siapkan_citra(data)
    f = M.ekstrak_fitur(kls)
    mask = M.segmentasi_sepatu(kls)
    f.update(M.fitur_klasik_plus(kls, mask))
    return {k: np.nan_to_num(np.asarray(v, np.float64)) for k, v in f.items()}, mask


@st.cache_data(max_entries=32, show_spinner="Menghitung embedding DINOv2...")
def fitur_dino(data: bytes) -> np.ndarray:
    dl, _ = siapkan_citra(data)
    return M.embedding_dino(ambil_dino(), dl)


# ---------------------------------------------------------------- prediksi
def prediksi(kunci: str, eksp: str, data: bytes) -> tuple[int, np.ndarray | None]:
    """-> (indeks kelas, probabilitas 3 kelas atau None untuk SVM tanpa probabilitas)."""
    info = MODEL_BY_KUNCI[kunci]
    mdl = ambil_model(kunci, eksp)
    if info.jenis == "svm":
        f, _ = fitur_klasik(data)
        x = np.hstack([f[k] for k in M.SET_KLASIK[kunci]])[None]
        return int(mdl.predict(x)[0]), None
    if info.jenis == "dino":
        p = mdl.predict_proba(fitur_dino(data))[0]
        return int(p.argmax()), p
    dl, _ = siapkan_citra(data)
    fn = (lambda z: mdl(pixel_values=z).logits) if info.jenis == "lora" else mdl
    p = M.prob_tta(fn, M.tensor(dl))
    return int(p.argmax()), p


def label_dari_nama(nama: str) -> str | None:
    """Label aktual dari nama file berpola Easy_001.jpg / Medium_... / Hard_... (None jika tidak ada)."""
    awal = nama.split("_")[0].split(".")[0].capitalize()
    return awal if awal in M.KELAS else None


def peta_perhatian(kunci: str, eksp: str, data: bytes) -> np.ndarray | None:
    info = MODEL_BY_KUNCI[kunci]
    if not info.punya_peta:
        return None
    dl, _ = siapkan_citra(data)
    mdl = ambil_model(kunci, eksp)
    peta = M.attention_rollout(mdl, dl) if info.jenis == "lora" else M.grad_cam(mdl, M.layer_cam(kunci, mdl), dl)
    return M.tumpuk_peta(dl, peta)
