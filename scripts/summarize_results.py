"""Print concise means from the generated experiment CSV files."""
import csv
import json
from pathlib import Path


folder = Path(__file__).resolve().parents[1] / "results" / "metrics"
for path in sorted(folder.glob("experiment_*.csv")):
    with open(path, newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    print(f"{path.name}: {len(rows)} rows")
    if "heldout" in path.name:
        for name in ("psnr_db", "ssim", "ssim_change", "runtime_seconds"):
            values = [float(row[name]) for row in rows]
            print(f"  mean {name}: {sum(values) / len(values):.5f}")
        print(f"  SSIM decreases: {sum(float(row['ssim_change']) < 0 for row in rows)}")
    if "frequency" in path.name:
        seen = set()
        for row in rows:
            key = (row["family"], row["cutoff"])
            if row["domain"] == "frequency" and key not in seen:
                seen.add(key)
                print(f"  step {key[0]} D0={key[1]}: overshoot {float(row['step_overshoot']):.4f}, "
                      f"undershoot {float(row['step_undershoot']):.4f}")
    if "intensity" in path.name:
        values = [row for row in rows if row["method"] == "equalize_numpy"]
        difference = sum(float(row["equalizer_mean_abs_difference"]) for row in values) / len(values)
        maximum = max(int(row["equalizer_max_abs_difference"]) for row in values)
        print(f"  NumPy/OpenCV equalizer: mean abs {difference:.5f}, max abs {maximum}")
frozen = json.loads((folder / "frozen_pipeline.json").read_text(encoding="utf-8"))
print("Frozen pipeline:", frozen["selected_order"])
