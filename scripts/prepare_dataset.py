"""Import an openly sourced image folder and freeze a source-level split."""
import argparse
import csv
from pathlib import Path
import random
import shutil

import cv2


ROOT = Path(__file__).resolve().parents[1]
EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}


def read_sources(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        return {row["filename"]: row for row in csv.DictReader(stream)}


def prepare(images_folder, source_table=None, seed=2026, test_count=10):
    images_folder = Path(images_folder)
    images = sorted(path for path in images_folder.iterdir()
                    if path.is_file() and path.suffix.lower() in EXTENSIONS)
    if len(images) < 30:
        raise ValueError(f"Need at least 30 distinct source images; found {len(images)}.")
    sources = read_sources(source_table) if source_table else {}
    split_file = ROOT / "dataset" / "splits" / "source_split.csv"
    split_file.parent.mkdir(parents=True, exist_ok=True)
    if split_file.exists():
        with open(split_file, newline="", encoding="utf-8") as stream:
            saved = {row["source_id"]: row["split"] for row in csv.DictReader(stream)}
        if set(saved) != {path.stem for path in images}:
            raise ValueError("Source set differs from the frozen split; use a new project copy to change it.")
    else:
        source_ids = [path.stem for path in images]
        test_ids = set(random.Random(seed).sample(source_ids, test_count))
        saved = {source_id: "test" if source_id in test_ids else "development" for source_id in source_ids}
        with open(split_file, "w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=["source_id", "split", "seed"])
            writer.writeheader()
            writer.writerows({"source_id": key, "split": value, "seed": seed} for key, value in saved.items())
    manifest_path = ROOT / "dataset" / "manifest.csv"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in images:
        row = sources.get(path.name, {})
        split = saved[path.stem]
        if cv2.imread(str(path), cv2.IMREAD_GRAYSCALE) is None:
            raise ValueError(f"Could not load image: {path}")
        destination = ROOT / "dataset" / "original" / split / path.name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        rows.append({"image_id": path.stem, "original_filename": path.name,
                     "source_url": row.get("source_url", ""),
                     "license": row.get("license", ""),
                     "clean_reference_available": "yes" if row.get("clean_reference_available", "yes").lower() == "yes" else "no",
                     "paired_reference_filename": path.name,
                     "reference_quality_note": row.get("reference_quality_note", "Source image before controlled degradation"),
                     "is_real_degraded": row.get("is_real_degraded", "no"), "split": split,
                     "degradation_type": "clean_reference", "degradation_parameters": "",
                     "random_seed": "", "clean_filename": path.name, "degraded_filename": ""})
    with open(manifest_path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    if sum(value == "test" for value in saved.values()) != test_count:
        raise ValueError("The fixed test split does not contain the requested number of sources.")
    return len(images), manifest_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("images_folder")
    parser.add_argument("--source-table", help="CSV with source_url, license and image notes")
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--test-count", type=int, default=10)
    args = parser.parse_args()
    count, path = prepare(args.images_folder, args.source_table, args.seed, args.test_count)
    print(f"Imported {count} distinct sources; test split frozen at {args.test_count}: {path}")
