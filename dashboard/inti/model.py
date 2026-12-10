"""Preprocessing, ekstraksi fitur, dan pemuatan model.

Semua fungsi di sini disalin dari notebook Klasifikasi_Kesulitan_Cuci_Sepatu_colab_fix.ipynb agar input ke model
sama persis dengan saat pelatihan di Google Colab.
"""
from __future__ import annotations

import io
import json
from pathlib import Path

import cv2
import joblib
import numpy as np
import torch
import torch.nn as nn
import torchvision
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener
from skimage.feature import local_binary_pattern
from torchvision.transforms import v2 as T

register_heif_opener()                     # sebagian foto iPhone tersimpan sebagai HEIC

HASIL_DIR = Path(__file__).resolve().parents[2] / "Hasil_Sepatu_ML_colab"
MODEL_DIR = HASIL_DIR / "model"
META = json.loads((MODEL_DIR / "metadata.json").read_text(encoding="utf-8"))

KELAS: list[str] = META["kelas"]
IMG_SIZE: int = META["img_size"]
UKURAN_KLASIK: int = META["ukuran_klasik"]
MEAN, STD = META["mean_imagenet"], META["std_imagenet"]
LORA_BASE: str = META["lora_base"]


# ---------------------------------------------------------------- preprocessing (notebook bagian 1.4 & 2.1)
def baca_rgb(data: bytes) -> Image.Image:
    """Decode JPEG/HEIC -> koreksi orientasi EXIF -> RGB."""
    with Image.open(io.BytesIO(data)) as im:
        im.draft("RGB", (IMG_SIZE * 3, IMG_SIZE * 3))
        return ImageOps.exif_transpose(im).convert("RGB")


def preprocess(img: Image.Image) -> tuple[np.ndarray, np.ndarray]:
    """-> (citra 224x224 untuk deep learning, citra 256x256 untuk fitur filter)."""
    dl = np.asarray(img.resize((IMG_SIZE, IMG_SIZE), Image.Resampling.BICUBIC))
    kls = np.asarray(img.resize((UKURAN_KLASIK, UKURAN_KLASIK), Image.Resampling.BICUBIC))
    return dl, kls


def ke_gray_blur(img_rgb):
    return cv2.GaussianBlur(cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY), (3, 3), 0)


# ---------------------------------------------------------------- Fitur 1-3: filter & histogram (notebook bagian 3.4)
GRID = 8


def terapkan_filter(img_rgb):
    blur = ke_gray_blur(img_rgb)
    gx = cv2.Sobel(blur, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(blur, cv2.CV_32F, 0, 1, ksize=3)
    mag, ang = cv2.cartToPolar(gx, gy, angleInDegrees=True)
    return {"gx": gx, "gy": gy, "mag": mag, "ang": ang,
            "canny": cv2.Canny(blur, 50, 150), "lap": cv2.Laplacian(blur, cv2.CV_32F, ksize=3)}


def per_grid(peta):
    h, w = peta.shape
    return [peta[r * h // GRID:(r + 1) * h // GRID, c * w // GRID:(c + 1) * w // GRID].mean()
            for r in range(GRID) for c in range(GRID)]


def hist_log(x, bins, maks):
    return np.histogram(np.log1p(x), bins=bins, range=(0, np.log1p(maks)))[0] / x.size


def ekstrak_fitur(img_rgb):
    f = terapkan_filter(img_rgb)
    mag, ang, lap, canny = f["mag"], f["ang"] % 180, np.abs(f["lap"]), f["canny"] > 0
    m = mag.ravel()
    hsv = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV)
    lab = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    return {
        "Sobel": np.concatenate([
            [m.mean(), m.std(), np.median(m), np.percentile(m, 90), np.percentile(m, 99),
             ((m - m.mean()) ** 3).mean() / (m.std() ** 3 + 1e-8)],
            hist_log(m, 32, 1500),
            np.histogram(ang, bins=18, range=(0, 180), weights=mag)[0] / (mag.sum() + 1e-8),
            per_grid(mag)]),
        "Canny": np.concatenate([[canny.mean()], per_grid(canny.astype(np.float32))]),
        "Laplacian": np.concatenate([[lap.mean(), lap.std(), f["lap"].var()], hist_log(lap.ravel(), 16, 1000)]),
        "Warna": np.concatenate([*(np.histogram(hsv[..., c], bins=16, range=(0, 180 if c == 0 else 256))[0] / hsv[..., c].size
                                   for c in range(3)), lab.mean(0), lab.std(0)]),
    }


# ---------------------------------------------------------------- Fitur 4: segmentasi + fitur ditingkatkan (bagian 2.4 & 3.5)
def segmentasi_sepatu(img, res=192, iterasi=5):
    """GrabCut: pisahkan sepatu dari latar. Return mask biner (1 = sepatu) seukuran img."""
    cv2.setRNGSeed(0)
    kecil = cv2.resize(img, (res, res), interpolation=cv2.INTER_AREA)
    mask = np.zeros((res, res), np.uint8)
    bg, fg = np.zeros((1, 65)), np.zeros((1, 65))
    kotak = (int(res * .05), int(res * .05), int(res * .90), int(res * .90))
    cv2.grabCut(cv2.cvtColor(kecil, cv2.COLOR_RGB2BGR), mask, kotak, bg, fg, iterasi, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 1, 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        terbesar = stats[1:, cv2.CC_STAT_AREA].max()
        m = np.isin(lab, [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= 0.15 * terbesar]).astype(np.uint8)
    if m.mean() < 0.03:
        m[:] = 0; m[int(res * .15):int(res * .85), int(res * .15):int(res * .85)] = 1
    return cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST)


GABOR = [cv2.getGaborKernel((21, 21), s, th, lam, 0.5, 0)
         for th in np.arange(0, np.pi, np.pi / 4) for s, lam in ((2, 5), (3, 8), (5, 12))]


def statistik_tepi(ch, area):
    mag = cv2.magnitude(cv2.Sobel(ch, cv2.CV_32F, 1, 0), cv2.Sobel(ch, cv2.CV_32F, 0, 1))[area]
    lap = np.abs(cv2.Laplacian(ch, cv2.CV_32F))[area]
    return [mag.mean(), mag.std(), *np.percentile(mag, [50, 75, 90, 97]), lap.mean(), lap.std(),
            *(np.histogram(np.log1p(mag), 16, (0, 7.5))[0] / mag.size)]


def fitur_klasik_plus(img, m):
    sepatu = m.astype(bool)
    area = cv2.erode(m, np.ones((5, 5), np.uint8)).astype(bool)
    if area.sum() < 50:
        area = sepatu
    gray = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), (3, 3), 0)
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    tepi_gray = statistik_tepi(gray, area) + [(cv2.Canny(gray, 50, 150) > 0)[area].mean()]
    tepi_warna = []
    for ch in (lab[..., 1], lab[..., 2], hsv[..., 1], lab[..., 0]):
        tepi_warna += statistik_tepi(cv2.GaussianBlur(ch, (3, 3), 0), area)
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    tekstur = []
    for k in GABOR:
        r = np.abs(cv2.filter2D(g.astype(np.float32) / 255, cv2.CV_32F, k))[area]
        tekstur += [r.mean(), r.std(), np.percentile(r, 90)]
    for P_, R_ in ((8, 1), (16, 2)):
        l = local_binary_pattern(g, P_, R_, "uniform")[area]
        tekstur += list(np.histogram(l, P_ + 2, (0, P_ + 2))[0] / l.size)
    L = lab.reshape(-1, 3)[sepatu.ravel()].astype(np.float32)
    a_, b_ = L[:, 1] - 128, L[:, 2] - 128
    warna = []
    for c, rentang in ((0, 180), (1, 256), (2, 256)):
        warna += list(np.histogram(hsv[..., c][sepatu], 16, (0, rentang))[0] / sepatu.sum())
    warna += [*L.mean(0), *L.std(0), *np.percentile(L, [10, 90], axis=0).ravel(),
              np.mean((b_ > 8) & (a_ > -2)), np.mean(b_ > 15), np.mean(L[:, 0] < 120), sepatu.mean()]
    return {"Tepi abu-abu (Sobel/Laplacian/Canny)": np.array(tepi_gray, np.float32),
            "Tepi kanal warna (Sobel/Laplacian)": np.array(tepi_warna, np.float32),
            "Tekstur (Gabor/LBP)": np.array(tekstur, np.float32),
            "Warna area sepatu": np.array(warna, np.float32)}


KELOMPOK_PLUS = ["Tepi abu-abu (Sobel/Laplacian/Canny)", "Tepi kanal warna (Sobel/Laplacian)",
                 "Tekstur (Gabor/LBP)", "Warna area sepatu"]
SET_KLASIK = {"fitur1_sobel_svm": ["Sobel"],
              "fitur2_baseline_svm": ["Sobel", "Canny", "Laplacian"],
              "fitur3_warna_svm": ["Sobel", "Canny", "Laplacian", "Warna"],
              "fitur4_ditingkatkan_svm": KELOMPOK_PLUS + ["Warna"]}


# ---------------------------------------------------------------- arsitektur deep learning (bagian 4.2, 4.3, 4.4)
def blok_conv(c_in, c_out):
    return nn.Sequential(
        nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU(),
        nn.Conv2d(c_out, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU(),
        nn.MaxPool2d(2))


class SepatuCNN(nn.Module):
    def __init__(self, n_kelas=3, dropout=0.4):
        super().__init__()
        self.features = nn.Sequential(blok_conv(3, 32), blok_conv(32, 64), blok_conv(64, 128), blok_conv(128, 256))
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(dropout), nn.Linear(256, n_kelas))

    def forward(self, x):
        return self.head(self.features(x))


def arsitektur_tl(nama: str) -> nn.Module:
    if nama == "resnet50":
        m = torchvision.models.resnet50(); m.fc = nn.Sequential(nn.Dropout(0.3), nn.Linear(m.fc.in_features, 3))
    elif nama == "mobilenetv3":
        m = torchvision.models.mobilenet_v3_large(); m.classifier[3] = nn.Linear(m.classifier[3].in_features, 3)
    else:
        m = torchvision.models.efficientnet_b0(); m.classifier = nn.Sequential(nn.Dropout(0.3), nn.Linear(m.classifier[1].in_features, 3))
    return m


def layer_cam(nama: str, m: nn.Module) -> nn.Module:
    """Lapisan konvolusi terakhir untuk Grad-CAM (sama dengan notebook bagian 6.2)."""
    return {"cnn_scratch": lambda: m.features[3][5], "resnet50": lambda: m.layer4[-1],
            "mobilenetv3": lambda: m.features[-1], "efficientnetb0": lambda: m.features[-1]}[nama]()


TF = T.Compose([T.ToImage(), T.ToDtype(torch.float32, scale=True), T.Normalize(MEAN, STD)])


def tensor(img_dl: np.ndarray) -> torch.Tensor:
    return TF(img_dl).unsqueeze(0)


@torch.no_grad()
def prob_tta(fn, x: torch.Tensor) -> np.ndarray:
    """Test-Time Augmentation: rata-rata softmax citra asli & citra dibalik horizontal."""
    return ((torch.softmax(fn(x), 1) + torch.softmax(fn(torch.flip(x, dims=[3])), 1)) / 2)[0].numpy()


# ---------------------------------------------------------------- pemuat model (dibungkus st.cache_resource di inti/layanan.py)
def muat_svm(file: str):
    return joblib.load(MODEL_DIR / file)


def muat_cnn(eksp: str) -> nn.Module:
    m = SepatuCNN(dropout=META["konfig_cnn"]["dropout"])
    m.load_state_dict(torch.load(MODEL_DIR / f"cnn_scratch_{eksp}.pt", map_location="cpu"))
    return m.eval()


def muat_tl(nama: str, eksp: str) -> nn.Module:
    m = arsitektur_tl(nama)
    m.load_state_dict(torch.load(MODEL_DIR / f"{nama}_{eksp}.pt", map_location="cpu"))
    return m.eval()


def muat_dino():
    from transformers import AutoModel
    return AutoModel.from_pretrained(LORA_BASE).eval()


def muat_lora(eksp: str):
    from peft import PeftModel
    from transformers import AutoModelForImageClassification
    base = AutoModelForImageClassification.from_pretrained(
        LORA_BASE, num_labels=len(KELAS), id2label=dict(enumerate(KELAS)), label2id={k: i for i, k in enumerate(KELAS)},
        ignore_mismatched_sizes=True, attn_implementation="eager")
    return PeftModel.from_pretrained(base, MODEL_DIR / f"lora_adapter_{eksp}").eval()


@torch.no_grad()
def embedding_dino(dino, img_dl: np.ndarray) -> np.ndarray:
    """Fitur 5: token [CLS] + rata-rata token patch DINOv2 (768 dimensi), dirata-rata dengan citra dibalik."""
    x = tensor(img_dl)
    f = lambda t: (lambda o: torch.cat([o.last_hidden_state[:, 0], o.last_hidden_state[:, 1:].mean(1)], 1))(dino(pixel_values=t))
    return ((f(x) + f(torch.flip(x, dims=[3]))) / 2).numpy()


# ---------------------------------------------------------------- peta perhatian
def grad_cam(model: nn.Module, layer: nn.Module, img_dl: np.ndarray) -> np.ndarray:
    simpan = {}

    def hook(_, __, out):
        simpan["akt"] = out
        out.register_hook(lambda g: simpan.__setitem__("grad", g))

    with torch.enable_grad():
        h = layer.register_forward_hook(hook)
        x = tensor(img_dl).requires_grad_(True)
        out = model(x); k = int(out.argmax(1))
        model.zero_grad(); out[0, k].backward(); h.remove()
    cam = torch.relu((simpan["grad"].mean(dim=(2, 3), keepdim=True) * simpan["akt"]).sum(1)).squeeze().detach().numpy()
    cam = np.asarray(Image.fromarray(cam).resize((IMG_SIZE, IMG_SIZE), Image.Resampling.BILINEAR))
    return (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)


@torch.no_grad()
def attention_rollout(lora, img_dl: np.ndarray) -> np.ndarray:
    out = lora(pixel_values=tensor(img_dl), output_attentions=True)
    hasil = torch.eye(out.attentions[0].shape[-1])
    for att in out.attentions:
        a = att[0].float().mean(0); a = a + torch.eye(a.shape[0]); hasil = (a / a.sum(-1, keepdim=True)) @ hasil
    peta = hasil[0, 1:]; s = int(peta.numel() ** 0.5); peta = peta[-s * s:].reshape(s, s).numpy()
    peta = np.asarray(Image.fromarray(peta).resize((IMG_SIZE, IMG_SIZE), Image.Resampling.BILINEAR))
    return (peta - peta.min()) / (peta.max() - peta.min() + 1e-8)


def tumpuk_peta(img_dl: np.ndarray, peta: np.ndarray, alpha: float = 0.45) -> np.ndarray:
    warna = cv2.cvtColor(cv2.applyColorMap((peta * 255).astype(np.uint8), cv2.COLORMAP_JET), cv2.COLOR_BGR2RGB)
    return (img_dl * (1 - alpha) + warna * alpha).astype(np.uint8)
