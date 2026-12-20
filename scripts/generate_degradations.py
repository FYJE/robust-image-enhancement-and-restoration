"""Make reproducible controlled degraded copies after the source split is fixed."""
import argparse
import csv
from pathlib import Path

import cv2

from src.metrics import synthetic_degradation


ROOT = Path(__file__).resolve().parents[1]
PAIRED_DATA = ROOT / "dataset" / "clean_reference"


def generate(seed=2026):
    manifest = PAIRED_DATA / "manifest.csv"
    if not manifest.exists():
        raise FileNotFoundError("Run scripts/prepare_dataset.py first.")
    with open(manifest, newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    output_rows = []
    settings = [("gaussian_noise", 0.04), ("salt_pepper", 0.04),
                ("uneven_illumination", 0.65), ("blur", 0.0)]
    for row in rows:
        source = PAIRED_DATA / "original" / row["split"] / row["clean_filename"]
        clean = cv2.imread(str(source), cv2.IMREAD_GRAYSCALE)
        if clean is None:
            raise ValueError(f"Missing clean source: {source}")
        for offset, (kind, strength) in enumerate(settings):
            image_seed = seed + int.from_bytes(row["image_id"].encode("utf-8")[:4].ljust(4, b"0"), "little") + offset
            degraded = synthetic_degradation(clean, kind, image_seed, strength)
            name = f"{row['image_id']}_{kind}.png"
            destination = PAIRED_DATA / "degraded" / row["split"] / kind
            destination.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(destination / name), degraded)
            output_rows.append({**row, "degradation_type": kind,
                                "degradation_parameters": f"strength={strength}; blur_size=5",
                                "random_seed": image_seed, "degraded_filename": name})
    result = PAIRED_DATA / "degradation_manifest.csv"
    with open(result, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=output_rows[0].keys())
        writer.writeheader()
        writer.writerows(output_rows)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    print(generate(args.seed))
