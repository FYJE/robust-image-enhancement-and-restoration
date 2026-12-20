"""Experiment 2: spatial smoothing on two noise types and three kernel sizes."""
import time

import cv2
import matplotlib.pyplot as plt
import numpy as np

from src.spatial_filters import gaussian_kernel
from experiments.common import FIGURES, load_sources, load_degraded, measure, write_csv, ensure_outputs


def run():
    ensure_outputs()
    rows = []
    sample = None
    for meta, reference in load_sources():
        for noise in ("gaussian_noise", "salt_pepper"):
            degraded = load_degraded(meta, noise)[1]
            for size in (3, 5, 7):
                for method in ("Mean", "Median", "Gaussian"):
                    started = time.perf_counter()
                    if method == "Mean":
                        kernel = np.full((size, size), 1 / (size * size), np.float32)
                    elif method == "Gaussian":
                        kernel = gaussian_kernel(size, 1.0)
                    if method in ("Mean", "Gaussian"):
                        output = cv2.filter2D(degraded, cv2.CV_8U, kernel, borderType=cv2.BORDER_REPLICATE)
                    else:
                        output = cv2.medianBlur(degraded, size)
                    metrics = measure(reference, output, started)
                    clean_edge = cv2.Laplacian(reference, cv2.CV_32F)
                    output_edge = cv2.Laplacian(output, cv2.CV_32F)
                    metrics["edge_mse"] = float(np.mean((clean_edge - output_edge) ** 2))
                    rows.append({"image_id": meta["image_id"], "noise": noise,
                                 "method": method, "kernel_size": size, **metrics})
                    if sample is None and noise == "salt_pepper":
                        sample = (reference, degraded, method, size, output)
    write_csv("experiment_02_spatial.csv", rows)
    reference, degraded, method, size, output = sample
    fig, axes = plt.subplots(1, 3, figsize=(10, 4))
    for axis, image, title in zip(axes, (reference, degraded, output),
                                  ("Source scan", "Salt-and-pepper noise", f"{method}, {size}x{size}")):
        axis.imshow(image, cmap="gray", vmin=0, vmax=255); axis.set_title(title); axis.axis("off")
    fig.tight_layout(); fig.savefig(FIGURES / "experiment_02_spatial.png", dpi=150); plt.close(fig)
    return len(rows)


if __name__ == "__main__":
    print(f"Rows: {run()}")
