"""Shared experiment file and metric helpers."""
import csv
import json
from pathlib import Path
import time

import cv2
import numpy as np

from src.metrics import psnr, ssim


ROOT = Path(__file__).resolve().parents[1]
PAIRED_DATA = ROOT / "dataset" / "clean_reference"
METRICS = ROOT / "results" / "metrics"
FIGURES = ROOT / "results" / "figures"
FINAL = ROOT / "results" / "final"
INTERMEDIATE = ROOT / "results" / "intermediate"


def ensure_outputs():
    for folder in (METRICS, FIGURES, FINAL, INTERMEDIATE):
        folder.mkdir(parents=True, exist_ok=True)


def load_sources(split="development"):
    manifest = PAIRED_DATA / "manifest.csv"
    if not manifest.exists():
        raise FileNotFoundError("Dataset manifest is missing; run the dataset import steps first.")
    with open(manifest, newline="", encoding="utf-8") as stream:
        rows = [row for row in csv.DictReader(stream) if row["split"] == split]
    result = []
    for row in rows:
        clean_path = PAIRED_DATA / "original" / split / row["clean_filename"]
        clean = cv2.imread(str(clean_path), cv2.IMREAD_GRAYSCALE)
        if clean is None:
            raise FileNotFoundError(clean_path)
        height, width = clean.shape
        scale = min(1.0, 512 / max(height, width))
        if scale < 1:
            clean = cv2.resize(clean, (round(width * scale), round(height * scale)), interpolation=cv2.INTER_AREA)
        result.append((row, clean))
    return result


def load_degraded(row, kind):
    path = PAIRED_DATA / "degraded" / row["split"] / kind / f"{row['image_id']}_{kind}.png"
    image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(f"Missing generated degradation: {path}")
    clean = cv2.imread(str(PAIRED_DATA / "original" / row["split"] / row["clean_filename"]),
                       cv2.IMREAD_GRAYSCALE)
    if clean.shape != image.shape:
        raise ValueError("Image and reference dimensions differ.")
    if max(clean.shape) > 512:
        scale = 512 / max(clean.shape)
        size = (round(clean.shape[1] * scale), round(clean.shape[0] * scale))
        clean = cv2.resize(clean, size, interpolation=cv2.INTER_AREA)
        image = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
    return clean, image


def measure(reference, output, started):
    runtime = time.perf_counter() - started
    return {"mse": float(np.mean((reference.astype(np.float32) - output.astype(np.float32)) ** 2)),
            "psnr_db": psnr(reference, output), "ssim": ssim(reference, output),
            "runtime_seconds": runtime}


def write_csv(name, rows):
    ensure_outputs()
    path = METRICS / name
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path


def write_json(name, value):
    ensure_outputs()
    path = METRICS / name
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")
    return path
