"""Import the 199 original FUNSD scans after the dataset terms are accepted."""
import csv
from pathlib import Path
import shutil

try:
    from .prepare_dataset import prepare
except ImportError:
    from prepare_dataset import prepare


ROOT = Path(__file__).resolve().parents[1]
FUNSD = ROOT / "dataset" / "funsd_source" / "dataset"


def import_funsd():
    image_paths = sorted(list((FUNSD / "training_data" / "images").glob("*.png"))
                         + list((FUNSD / "testing_data" / "images").glob("*.png")))
    if len(image_paths) != 199:
        raise ValueError(f"Expected 199 original FUNSD scans; found {len(image_paths)}.")
    staging = ROOT / "dataset" / "funsd_import"
    staging.mkdir(parents=True, exist_ok=True)
    info = staging / "source_info.csv"
    with open(info, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["filename", "source_url", "license",
                                                     "clean_reference_available", "reference_quality_note",
                                                     "is_real_degraded"])
        writer.writeheader()
        for source in image_paths:
            shutil.copy2(source, staging / source.name)
            writer.writerow({"filename": source.name,
                             "source_url": "https://guillaumejaume.github.io/FUNSD/",
                             "license": "FUNSD non-commercial research/educational terms; underlying image rights may vary",
                             "clean_reference_available": "no",
                             "reference_quality_note": "Naturally noisy FUNSD source scan; paired baseline only, not a pristine reference",
                             "is_real_degraded": "yes"})
    count, manifest = prepare(staging, info, seed=2026, test_count=10)
    return count, manifest


if __name__ == "__main__":
    print(import_funsd())
