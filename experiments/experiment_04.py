"""Experiment 4: compare processing order using development images only."""
import time

import matplotlib.pyplot as plt

from src.histogram import equalize_numpy
from src.intensity import contrast_stretch, gamma_transform
from src.spatial_filters import apply_spatial
from experiments.common import FIGURES, load_sources, load_degraded, measure, write_csv, write_json, ensure_outputs


ORDERS = {
    "median_then_stretch": lambda image: contrast_stretch(apply_spatial(image, "Median", 3)),
    "stretch_then_median": lambda image: apply_spatial(contrast_stretch(image), "Median", 3),
    "gamma_then_gaussian": lambda image: apply_spatial(gamma_transform(image, 0.8), "Gaussian", 3, 1.0),
}


def run():
    ensure_outputs()
    rows = []
    for meta, reference in load_sources():
        for noise in ("gaussian_noise", "salt_pepper"):
            degraded = load_degraded(meta, noise)[1]
            for name, operation in ORDERS.items():
                started = time.perf_counter()
                output = operation(degraded)
                metrics = measure(reference, output, started)
                rows.append({"image_id": meta["image_id"], "noise": noise, "order": name, **metrics})
    result_path = write_csv("experiment_04_order.csv", rows)
    averages = {}
    for name in ORDERS:
        group = [row for row in rows if row["order"] == name]
        averages[name] = {key: sum(float(row[key]) for row in group) / len(group)
                          for key in ("mse", "psnr_db", "ssim", "runtime_seconds")}
    chosen = max(averages, key=lambda name: averages[name]["ssim"])
    # The selected order and parameters are written before any held-out images are opened.
    frozen = {"selected_order": chosen, "criterion": "highest mean SSIM on development Gaussian and salt-and-pepper cases",
              "development_means": averages, "parameters": {"median_kernel": 3, "contrast_stretch": True,
                                                                "gamma": 0.8, "gaussian_kernel": 3, "sigma": 1.0},
              "heldout_sources_used_for_selection": False,
              "dataset": "NIST SD6 clean-reference subset",
              "development_source_ids": [meta["image_id"] for meta, _ in load_sources("development")],
              "test_source_ids": [],
              "selection_completed_before_test": True}
    write_json("frozen_pipeline.json", frozen)
    representative = load_sources()[0][1]
    representative_meta = load_sources()[0][0]
    degraded = load_degraded(representative_meta, "salt_pepper")[1]
    fig, axes = plt.subplots(1, 4, figsize=(12, 4))
    panes = [("Source", representative), ("Noisy", degraded)]
    for axis, (name, image) in zip(axes, panes):
        axis.imshow(image, cmap="gray", vmin=0, vmax=255); axis.set_title(name); axis.axis("off")
    for axis, (name, operation) in zip(axes[2:], list(ORDERS.items())[:2]):
        axis.imshow(operation(degraded), cmap="gray", vmin=0, vmax=255); axis.set_title(name); axis.axis("off")
    fig.tight_layout(); fig.savefig(FIGURES / "experiment_04_order.png", dpi=150); plt.close(fig)
    return len(rows), chosen


if __name__ == "__main__":
    count, chosen = run()
    print(f"Rows: {count}; frozen order: {chosen}")
