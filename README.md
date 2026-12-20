# Robust Image Enhancement and Restoration System

An undergraduate Digital Image Processing project for enhancing scanned documents with classical methods. It uses NumPy, OpenCV, FFTs, and a Tkinter desktop interface. It uses no trained model or AI image service.

> **GitHub submission package.** This repository is deliberately kept lightweight for sharing. It includes the complete source code, five experiment outputs, figures, numerical metrics, documentation, the final report, data manifests, and one real document sample. The full 459 MB data collection and generated image outputs are not duplicated here. See [DATASET_NOTICE.md](DATASET_NOTICE.md) for provenance, retrieval, and regeneration instructions.

## Environment

Tested on Windows with Python 3.13.13. Tkinter comes with the full Windows Python installation. From this folder, create and install the project environment:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Tested dependency versions are pinned in `requirements.txt`. A system with another Python version may need a compatible package set.

## Dataset and provenance

The project keeps real degraded examples separate from its clean-reference evaluation data.

- **FUNSD:** 199 real, naturally degraded document scans in `dataset/original/`, described by `dataset/manifest.csv`. They support real-world visual review only because no aligned pristine pages are available. FUNSD permits non-commercial research and education; its source scans originate in RVL-CDIP and underlying image rights may vary. See `dataset/LICENSE_NOTICE.md` before sharing.
- **NIST SD6 (SFRS2):** 30 original binary PNG form pages in `dataset/clean_reference/original/`, with exactly 20 development and 10 held-out test sources. The pages are computer-synthesized 1988 forms with generated handprint and no real tax data. They are clean digital references for our controlled degradation experiments, not natural optical scans. Provenance, archive member, source submission, split, terms note and SHA-256 are in `dataset/clean_reference/manifest.csv`; the frozen split is `dataset/clean_reference/splits/source_split.csv`.

The official NIST page identifies SD6 as a free download and describes the synthesized pages: [NIST SD6](https://www.nist.gov/srd/nist-special-database-6). Its [user guide](https://doi.org/10.6028/NIST.NSRDS.6-2017) describes the collection. NIST does not state a separate image license on that page; the project records this and does not claim blanket redistribution rights. The 30 source PNGs were retrieved with HTTP byte ranges from the official archive rather than downloading the full 970 MB ZIP. Recreate the selected subset with:

FUNSD retains its dataset-provided development/test assignment in its own manifest for provenance. That assignment does not control quantitative experiments: the clean-reference benchmark and all paired variants use only the separate, fixed NIST 20/10 split.

```powershell
.\.venv\Scripts\python.exe -m scripts.import_nist_sd6
```

After the split is fixed, generate the four paired degradation types and their seed/parameter manifest:

```powershell
.\.venv\Scripts\python.exe -m scripts.generate_degradations --seed 2026
```

All development experiments use the 20 NIST development pages. Experiment 4 writes `results/metrics/frozen_pipeline.json`; only then does Experiment 5 calculate MSE, PSNR and SSIM on the 10 held-out source pages against their original clean PNGs. No FUNSD metric is represented as full-reference quality. The real FUNSD images remain the basis of the student visual review template.

## Run the application

```powershell
.\.venv\Scripts\python.exe main.py
```

Load an unseen grayscale or color image, select an intensity, spatial or frequency algorithm, adjust gamma/kernel/sigma/sharpening/cutoff/order, and press **Process**. The window shows before/after images, overlaid histograms, and the centered log magnitude spectrum. The final image can be saved with **Save result**. Processed images and frequency intermediate arrays are also written beneath `results/intermediate/`.

The app converts input to grayscale. Frequency high-pass output is the raw signed high-frequency response after display-range clipping; choose **Frequency high-pass sharpen** to add that response to the source. The Laplacian option shows the signed response after clipping; Sharpen performs source-minus-Laplacian.

## Run checks and experiments

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m compileall -q src experiments scripts main.py
.\.venv\Scripts\python.exe run_experiments.py
.\.venv\Scripts\python.exe -m scripts.verify_project
```

The runner saves analysis, runs Experiments 1-4 on development images, freezes the selected processing order from development results, then evaluates Experiment 5 on the 10 held-out source identities. Individual experiment modules can be run as `-m experiments.experiment_01` through `-m experiments.experiment_05`; do not run Experiment 5 before the frozen configuration exists.

Results are stored in `results/metrics/` (CSV and JSON), `results/figures/`, `results/intermediate/`, and `results/final/`. `EXPERIMENT_LOG.md` records actual execution and runtime results. The technical report generator is:

```powershell
.\.venv\Scripts\python.exe -m report.generate_report
```

The report is produced as editable DOCX and PDF and must be regenerated after changing experiment outputs.

Before submission, students must complete `results/analysis/no_reference_visual_review.csv` for native scans that lack pristine references, and fill `CONTRIBUTIONS.md` with truthful team details. Do not enter PSNR/SSIM for a scan without a valid aligned reference.

## Source layout

- `src/`: image analysis, intensity, histogram, spatial/frequency filters, metrics, pipeline and GUI.
- `scripts/`: official NIST subset import, FUNSD provenance, paired degradations, and representative analysis.
- `experiments/`: five controlled experiments.
- `dataset/`: FUNSD real degraded examples and the separate NIST clean-reference pairs, split and manifests.
- `tests/`: small numerical checks with known outputs.
- `report/`: generated technical report and report-generation source.
- `docs/PRACTICAL_DEFENSE.md`: algorithm and oral-defense notes.
- `REQUIREMENTS_CHECKLIST.md`: status and evidence against the instructor brief.
