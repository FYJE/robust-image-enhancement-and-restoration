# Requirements checklist

Statuses follow the instructor's four labels and are backed by files or run outputs.

| Instructor requirement | Implementation and evidence | Status | Limitation |
|---|---|---|---|
| Classical enhancement/restoration in one real-world domain, without pretrained AI | Scanned documents; `src/pipeline.py`; `AI_DISCLOSURE.md` | COMPLETED AND VERIFIED | |
| At least 30 distinct document sources; exactly 10 held-out test images; real degraded examples | `dataset/clean_reference/manifest.csv`; `dataset/manifest.csv` | COMPLETED AND VERIFIED | 30 distinct NIST source submissions split 20/10; 199 native FUNSD degraded scans are separate. |
| Genuine clean references and controlled degraded pairs for full-reference metrics | `dataset/clean_reference/original/`; `dataset/clean_reference/degraded/` | COMPLETED AND VERIFIED | Original NIST SD6 source PNGs are clean digital references; pages are synthesized forms, not optical scans. |
| Gaussian, salt-and-pepper, uneven illumination and blur; reproducible parameters/seeds | `scripts/generate_degradations.py`; `dataset/clean_reference/degradation_manifest.csv` | COMPLETED AND VERIFIED | 120 variants generated from 30 source pages. |
| Split by source identity before degradation; prevent leakage | `dataset/clean_reference/splits/source_split.csv`; `results/metrics/frozen_pipeline.json` | COMPLETED AND VERIFIED | 20 development and 10 test source submissions; no overlap; pipeline frozen before test evaluation. |
| Manifest includes IDs, filenames, source provenance/terms, reference status, split, settings, seed, hashes and pair names | `dataset/clean_reference/manifest.csv`; `dataset/clean_reference/degradation_manifest.csv`; `dataset/manifest.csv` | COMPLETED AND VERIFIED | NIST has no separate image license statement on its dataset page; see terms field. FUNSD rights notice: `dataset/LICENSE_NOTICE.md`. |
| Histograms, normalized histograms, statistics and visualizations | `src/image_analysis.py`; `results/analysis/representative_analysis.json`; `results/figures/representative_histogram.png` | COMPLETED AND VERIFIED | |
| 3x3 neighborhood, N4, ND, N8, 4/8-adjacency and set V | `src/image_analysis.py`; `results/analysis/representative_analysis.json` | COMPLETED AND VERIFIED | |
| Gamma below/equal/above 1; contrast stretching and constant-input behavior | `src/intensity.py`; Experiment 1; unit tests | COMPLETED AND VERIFIED | |
| NumPy and OpenCV histogram equalization, explicit CDF/mapping, comparison | `src/histogram.py`; Experiment 1; representative analysis JSON | COMPLETED AND VERIFIED | NumPy/OpenCV output arrays were identical on evaluated scans. |
| Mean, median, Gaussian, Laplacian, sharpening; parameter controls | `src/spatial_filters.py`; `src/gui.py`; Experiments 2 and 4 | COMPLETED AND VERIFIED | |
| NumPy convolution from scratch; explicit boundary; OpenCV comparison/timing; manual trace | `src/spatial_filters.py`; representative analysis JSON; `docs/PRACTICAL_DEFENSE.md` | COMPLETED AND VERIFIED | |
| FFT low/high-pass and six ideal, Butterworth, Gaussian masks; cutoff/order controls | `src/frequency_filters.py`; `src/gui.py`; unit tests | COMPLETED AND VERIFIED | |
| Display/save spectra, masks, filtered spectrum and output; cutoff, ringing and detail analysis | `src/gui.py`; `results/metrics/experiment_03_frequency.csv`; Experiment 3 figure | COMPLETED AND VERIFIED | Step-edge over/undershoot measured for each family/cutoff. |
| Functional GUI for unseen images; parameters, before/after, histograms/spectra, saving | `src/gui.py`; `main.py`; `results/final/unseen_image_smoke/` | COMPLETED AND VERIFIED | Hidden Tk smoke run built the UI, plotted a frequency result and saved outputs. |
| Experiment 1: intensity transforms/equalization under low contrast and uneven light | `results/metrics/experiment_01_intensity.csv` | COMPLETED AND VERIFIED | 240 measured cases across 20 clean development references. |
| Experiment 2: three spatial filters, multiple kernels, two noise types and edge preservation | `results/metrics/experiment_02_spatial.csv` | COMPLETED AND VERIFIED | 360 cases; metrics against original clean references. |
| Experiment 3: spatial/frequency smoothing, varied cutoff, artifacts/detail/time | `results/metrics/experiment_03_frequency.csv` | COMPLETED AND VERIFIED | 200 cases including step-edge ringing. |
| Experiment 4: at least three processing orders, selected on development images | `results/metrics/experiment_04_order.csv`; `results/metrics/frozen_pipeline.json` | COMPLETED AND VERIFIED | 120 cases; selected from development only before held-out evaluation. |
| Experiment 5: frozen pipeline on 10 held-out sources; metrics, runtime, failures | `results/metrics/experiment_05_heldout.csv` | COMPLETED AND VERIFIED | 40 held-out pairs against original NIST PNGs; SSIM fell in 40/40 and PSNR in 30/40 versus degraded input. |
| 6-10 page report with real figures/tables and experiment log | `report/technical_report.docx`; `report/technical_report.pdf`; `EXPERIMENT_LOG.md` | COMPLETED AND VERIFIED | Both formats render to 9 pages. |
| Complete source, dependencies, runnable pipeline, dataset and outputs | `src/`; `scripts/`; `requirements.txt`; `README.md`; `dataset/`; `results/` | COMPLETED AND VERIFIED | |
| Git history and individual contribution statement | Project `.git`; `CONTRIBUTIONS.md` | IMPLEMENTED BUT NOT VERIFIED | One genuine project snapshot commit by Codex; student contribution fields require truthful student completion. |
| Practical defense guide with manual traces and parameter explanations | `docs/PRACTICAL_DEFENSE.md` | COMPLETED AND VERIFIED | Oral discussion itself requires students/instructor. |
| Disclose AI assistance and student responsibility | `AI_DISCLOSURE.md` | COMPLETED AND VERIFIED | |
| Audit against the rubric without claiming a grade | This file; `REQUIREMENTS_AUDIT.md` | COMPLETED AND VERIFIED | No score claimed. |
