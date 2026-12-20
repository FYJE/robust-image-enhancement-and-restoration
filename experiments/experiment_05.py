"""Experiment 5: evaluate the frozen pipeline on the held-out source split."""
import json
import time

import cv2

from src.intensity import contrast_stretch, gamma_transform
from src.metrics import psnr, ssim
from src.spatial_filters import apply_spatial
from experiments.common import FINAL, load_sources, load_degraded, measure, write_csv, ensure_outputs


def run():
    ensure_outputs()
    config_path = __import__("experiments.common", fromlist=["METRICS"]).METRICS / "frozen_pipeline.json"
    if not config_path.exists():
        raise FileNotFoundError("Run experiment 4 and freeze the final pipeline first.")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    operations = {
        "median_then_stretch": lambda image: contrast_stretch(apply_spatial(image, "Median", 3)),
        "stretch_then_median": lambda image: apply_spatial(contrast_stretch(image), "Median", 3),
        "gamma_then_gaussian": lambda image: apply_spatial(gamma_transform(image, 0.8), "Gaussian", 3, 1.0),
    }
    operation = operations[config["selected_order"]]
    rows = []
    for meta, reference in load_sources("test"):
        for kind in ("gaussian_noise", "salt_pepper", "uneven_illumination", "blur"):
            reference, degraded = load_degraded(meta, kind)
            started = time.perf_counter()
            output = operation(degraded)
            metrics = measure(reference, output, started)
            metrics["baseline_psnr_db"] = psnr(reference, degraded)
            metrics["baseline_ssim"] = ssim(reference, degraded)
            metrics["psnr_change"] = metrics["psnr_db"] - metrics["baseline_psnr_db"]
            metrics["ssim_change"] = metrics["ssim"] - metrics["baseline_ssim"]
            rows.append({"image_id": meta["image_id"], "degradation": kind,
                         "pipeline": config["selected_order"], "reference": "NIST SD6 clean source PNG", **metrics})
            output_path = FINAL / f"{meta['image_id']}_{kind}_final.png"
            cv2.imwrite(str(output_path), output)
            intermediate = __import__("experiments.common", fromlist=["INTERMEDIATE"]).INTERMEDIATE / meta["image_id"]
            intermediate.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(intermediate / f"{kind}_input.png"), degraded)
            cv2.imwrite(str(intermediate / f"{kind}_output.png"), output)
    write_csv("experiment_05_heldout.csv", rows)
    return len(rows)


if __name__ == "__main__":
    print(f"Rows: {run()}")
