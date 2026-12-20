"""Audit dataset splits and run representative unseen-image smoke checks."""
import csv
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

from experiments.common import FINAL, ROOT, load_degraded, load_sources
from src.metrics import psnr, ssim
from src.pipeline import process


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def main():
    sources = read_csv(ROOT / "dataset" / "clean_reference" / "manifest.csv")
    ids = [row["image_id"] for row in sources]
    assert len(ids) == len(set(ids)) == 30
    dev = {row["image_id"] for row in sources if row["split"] == "development"}
    test = {row["image_id"] for row in sources if row["split"] == "test"}
    assert len(test) == 10 and len(dev) == 20 and not dev.intersection(test)
    assert len({row["source_submission"] for row in sources}) == 30
    assert all(row["clean_reference_available"] == "yes" for row in sources)
    assert len({row["sha256"] for row in sources}) == 30
    for row in sources:
        source_path = ROOT / "dataset" / "clean_reference" / "original" / row["split"] / row["clean_filename"]
        assert hashlib.sha256(source_path.read_bytes()).hexdigest() == row["sha256"]
    degraded = read_csv(ROOT / "dataset" / "clean_reference" / "degradation_manifest.csv")
    assert len(degraded) == len(ids) * 4
    assert {row["degradation_type"] for row in degraded} == {
        "gaussian_noise", "salt_pepper", "uneven_illumination", "blur"}
    funsd = read_csv(ROOT / "dataset" / "manifest.csv")
    assert len(funsd) == 199 and all(row["is_real_degraded"] == "yes" for row in funsd)

    frozen_path = ROOT / "results" / "metrics" / "frozen_pipeline.json"
    heldout_path = ROOT / "results" / "metrics" / "experiment_05_heldout.csv"
    assert frozen_path.exists() and heldout_path.exists()
    frozen = __import__("json").loads(frozen_path.read_text(encoding="utf-8"))
    heldout = read_csv(heldout_path)
    assert frozen["heldout_sources_used_for_selection"] is False
    assert len(heldout) == 40 and {row["image_id"] for row in heldout} == test
    assert all(row["reference"] == "NIST SD6 clean source PNG" for row in heldout)
    assert all(row["pipeline"] == frozen["selected_order"] for row in heldout)
    assert set(frozen["development_source_ids"]) == dev
    assert len({(row["image_id"], row["degradation"]) for row in heldout}) == 40

    source_rows = {row["image_id"]: row for row in sources}
    for row in heldout:
        reference, degraded_image = load_degraded(source_rows[row["image_id"]], row["degradation"])
        output_path = FINAL / f"{row['image_id']}_{row['degradation']}_final.png"
        output = cv2.imread(str(output_path), cv2.IMREAD_GRAYSCALE)
        assert output is not None and output.shape == reference.shape
        measured_mse = float(np.mean((reference.astype(np.float32) - output.astype(np.float32)) ** 2))
        assert np.isclose(measured_mse, float(row["mse"]), atol=0.01)
        assert np.isclose(psnr(reference, output), float(row["psnr_db"]), atol=1e-6)
        assert np.isclose(ssim(reference, output), float(row["ssim"]), atol=1e-6)
        assert np.isclose(psnr(reference, degraded_image), float(row["baseline_psnr_db"]), atol=1e-6)
        assert np.isclose(ssim(reference, degraded_image), float(row["baseline_ssim"]), atol=1e-6)

    meta, unseen = load_sources("test")[0]
    final_dir = FINAL / "unseen_image_smoke"
    final_dir.mkdir(parents=True, exist_ok=True)
    algorithms = ["Gamma", "Contrast stretch", "Histogram equalization", "Mean", "Median",
                  "Gaussian", "Laplacian", "Sharpen", "Frequency low-pass",
                  "Frequency high-pass", "Frequency high-pass sharpen"]
    for name in algorithms:
        output, details = process(unseen, name, gamma=0.7, kernel_size=3, sigma=1.0,
                                  cutoff=30, filter_family="Gaussian", filter_order=2, amount=0.8)
        assert output.shape == unseen.shape and output.dtype == np.uint8
        if details:
            for key in ("spectrum", "mask", "filtered_spectrum"):
                assert key in details and details[key].shape == unseen.shape
                scaled = cv2.normalize(details[key].astype(np.float32), None, 0, 255,
                                       cv2.NORM_MINMAX).astype(np.uint8)
                cv2.imwrite(str(final_dir / f"{name.replace(' ', '_')}_{key}.png"), scaled)
        cv2.imwrite(str(final_dir / f"{name.replace(' ', '_')}.png"), output)
    return {"clean_source_count": len(ids), "development_count": len(dev), "test_count": len(test),
            "funsd_real_degraded_count": len(funsd), "degraded_variants": len(degraded),
            "heldout_pairs_recalculated": len(heldout), "unseen_image": meta["image_id"],
            "algorithms_smoke_checked": len(algorithms)}


if __name__ == "__main__":
    print(main())
