"""Experiment 3: spatial and FFT smoothing across cutoffs and filter families."""
import time

import cv2
import matplotlib.pyplot as plt
import numpy as np

from src.frequency_filters import apply_frequency
from experiments.common import FIGURES, load_sources, load_degraded, measure, write_csv, ensure_outputs


def run():
    ensure_outputs()
    rows = []
    sample = None
    edge = np.zeros((128, 128), dtype=np.float32)
    edge[:, 64:] = 255
    ringing = {}
    for family in ("Ideal", "Butterworth", "Gaussian"):
        for cutoff in (10, 30, 60):
            _, edge_details = apply_frequency(edge, family, "low", cutoff, order=2)
            raw_edge = edge_details["raw_response"]
            ringing[(family, cutoff)] = (float(max(0.0, raw_edge.max() - 255.0)),
                                         float(max(0.0, -raw_edge.min())))
    for meta, reference in load_sources():
        degraded = load_degraded(meta, "gaussian_noise")[1]
        started = time.perf_counter()
        spatial = cv2.GaussianBlur(degraded, (5, 5), 1.0, borderType=cv2.BORDER_REPLICATE)
        metrics = measure(reference, spatial, started)
        metrics["step_overshoot"] = ""
        metrics["step_undershoot"] = ""
        rows.append({"image_id": meta["image_id"], "domain": "spatial", "family": "Gaussian",
                     "cutoff": "none", **metrics})
        for family in ("Ideal", "Butterworth", "Gaussian"):
            for cutoff in (10, 30, 60):
                started = time.perf_counter()
                output, details = apply_frequency(degraded, family, "low", cutoff, order=2)
                metrics = measure(reference, output, started)
                metrics["step_overshoot"], metrics["step_undershoot"] = ringing[(family, cutoff)]
                rows.append({"image_id": meta["image_id"], "domain": "frequency", "family": family,
                             "cutoff": cutoff, **metrics})
                if sample is None and family == "Ideal" and cutoff == 30:
                    sample = (reference, degraded, output, details)
    write_csv("experiment_03_frequency.csv", rows)
    reference, degraded, output, details = sample
    fig, axes = plt.subplots(2, 3, figsize=(11, 7))
    panels = [(reference, "Source scan"), (degraded, "Gaussian noise"), (output, "Ideal LP, D0=30"),
              (details["spectrum"], "Centered log spectrum"), (details["mask"], "Ideal LP mask"),
              (details["filtered_spectrum"], "Filtered spectrum")]
    for axis, (image, title) in zip(axes.flat, panels):
        axis.imshow(image, cmap="gray"); axis.set_title(title); axis.axis("off")
    fig.tight_layout(); fig.savefig(FIGURES / "experiment_03_frequency.png", dpi=150); plt.close(fig)
    return len(rows)


if __name__ == "__main__":
    print(f"Rows: {run()}")
