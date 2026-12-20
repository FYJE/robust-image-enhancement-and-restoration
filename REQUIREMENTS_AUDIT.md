# Audit against the instructor's semester-project brief

The instructor's two-page brief is authoritative. This audit covers its objective, technical requirements, five experiments, deliverables, and practical defense. It distinguishes verified evidence from items that still need student action.

| Requirement | Implementation / evidence | Status | Limitation |
|---|---|---|---|
| Classical DIP in one practical domain without pretrained AI | Scanned documents; src/pipeline.py; AI_DISCLOSURE.md | COMPLETED AND VERIFIED | |
| Group size at most two | CONTRIBUTIONS.md | INCOMPLETE | Student roster was not supplied; students must confirm the team size. |
| At least 30 distinct document sources; exactly 10 held out | dataset/clean_reference/manifest.csv; dataset/clean_reference/splits/source_split.csv | COMPLETED AND VERIFIED | 30 source pages from 30 distinct NIST submissions; 20 development, 10 test. |
| Real degraded images | Native FUNSD noisy form scans; manifest is_real_degraded=yes | COMPLETED AND VERIFIED | Students should visually review the particular scans selected for the report. |
| Real degraded images for application-domain assessment | Native FUNSD scans; dataset/manifest.csv | COMPLETED AND VERIFIED | 199 original scans; no pristine pair is claimed; visual review remains for students. |
| Clean references paired with controlled variants | dataset/clean_reference/original/; dataset/clean_reference/degraded/ | COMPLETED AND VERIFIED | NIST SD6 supplies original clean binary PNGs; source pages are synthesized forms, not natural scans. |
| Four reproducible degradations | src/metrics.py; scripts/generate_degradations.py; dataset/clean_reference/degradation_manifest.csv | COMPLETED AND VERIFIED | 120 variants from 30 clean references; fixed seed/settings. |
| Source-level 20/10 split before variants; no leakage | dataset/clean_reference/splits/source_split.csv | COMPLETED AND VERIFIED | Distinct source submission IDs in each split; zero overlap. |
| Provenance, terms, split, reference status, settings, seeds, hashes and pair names recorded | dataset/clean_reference/manifest.csv; dataset/clean_reference/degradation_manifest.csv; dataset/LICENSE_NOTICE.md | COMPLETED AND VERIFIED | NIST SD6 free archive; no separate image license statement found on dataset page. FUNSD underlying rights vary. |
| Histograms, normalized histograms and intensity statistics | src/image_analysis.py; results/analysis/representative_analysis.json; results/figures/representative_histogram.png | COMPLETED AND VERIFIED | |
| Actual 3x3 neighborhood, N4, ND, N8, adjacency and set V | src/image_analysis.py; representative_analysis.json | COMPLETED AND VERIFIED | Example is extracted from a thresholded development scan. |
| Gamma and contrast stretching | src/intensity.py; Experiment 1; unit tests | COMPLETED AND VERIFIED | Gamma 0.5, 1.0 and 1.8 compared. |
| NumPy/OpenCV histogram equalization and comparison | src/histogram.py; Experiment 1; representative_analysis.json | COMPLETED AND VERIFIED | Arrays were identical on evaluated scans (mean/max absolute difference 0). |
| Spatial filters and adjustable parameters | src/spatial_filters.py; src/gui.py; Experiments 2 and 4 | COMPLETED AND VERIFIED | Mean, median, Gaussian, Laplacian and sharpening; size, sigma and strength controls. |
| Scratch convolution, boundary, OpenCV comparison, timing and manual trace | src/spatial_filters.py; representative_analysis.json; docs/PRACTICAL_DEFENSE.md | COMPLETED AND VERIFIED | Kernel reversal matches convolution to OpenCV correlation; replication padding used. |
| FFT LP/HP and six classical masks | src/frequency_filters.py; GUI; tests | COMPLETED AND VERIFIED | Ideal, Butterworth and Gaussian LP/HP; cutoff/order controls. |
| Display/save spectrum, mask, filtered spectrum and output | src/gui.py; results/final/unseen_image_smoke/ | COMPLETED AND VERIFIED | Hidden Tk smoke test plotted and saved a frequency result. |
| Cutoff, detail and ringing analysis | results/metrics/experiment_03_frequency.csv; Experiment 3 figure | COMPLETED AND VERIFIED | Step-edge overshoot and undershoot measured by family and cutoff. |
| Interactive GUI for unseen images with parameters and saving | src/gui.py; main.py; smoke output folder | COMPLETED AND VERIFIED | One held-out scan smoke-tested after the pipeline was frozen; it did not tune the pipeline. |
| Experiment 1 intensity transforms and equalization | results/metrics/experiment_01_intensity.csv | COMPLETED AND VERIFIED | 240 measured cases on 20 development sources. |
| Experiment 2 filters, kernels, noise types and edge preservation | results/metrics/experiment_02_spatial.csv | COMPLETED AND VERIFIED | 360 cases with paired clean-reference metrics, edge MSE and runtime. |
| Experiment 3 spatial/frequency filtering and cutoff | results/metrics/experiment_03_frequency.csv | COMPLETED AND VERIFIED | 200 measured cases. |
| Experiment 4 three or more processing orders; development-only selection | results/metrics/experiment_04_order.csv; frozen_pipeline.json | COMPLETED AND VERIFIED | 120 development cases; pipeline frozen before test evaluation. |
| Experiment 5 frozen pipeline on held-out sources | results/metrics/experiment_05_heldout.csv; results/final/ | COMPLETED AND VERIFIED | 40 pairs from 10 sources; PSNR and SSIM use original NIST PNGs. SSIM fell in 40/40 and PSNR in 30/40 outputs versus degraded inputs; failures are reported. |
| Visual review of native scans without pristine references | results/analysis/no_reference_visual_review.csv; report criteria | IMPLEMENTED BUT NOT VERIFIED | Template lists text stroke, background uniformity, clipping, ringing and notes; students still need to complete observations. |
| Report of 6-10 pages with actual figures, comparisons and failures | report/technical_report.docx; report/technical_report.pdf; EXPERIMENT_LOG.md | COMPLETED AND VERIFIED | Editable DOCX and PDF each render to 9 pages. MSE, PSNR, SSIM and runtime are reported. |
| Runnable source, dataset, dependencies, outputs and instructions | README.md; src/; scripts/; experiments/; dataset/; results/ | COMPLETED AND VERIFIED | Exact setup and run commands are in README. |
| Git history | Project-local Git repository | COMPLETED AND VERIFIED | One genuine initial snapshot commit by Codex; the existing parent workspace had no commits and no student history was fabricated. |
| Individual contribution statement | CONTRIBUTIONS.md | INCOMPLETE | Students must fill the fields truthfully. |
| Practical defense guide | docs/PRACTICAL_DEFENSE.md | COMPLETED AND VERIFIED | Individual oral performance remains for students/instructor. |
| AI assistance disclosure | AI_DISCLOSURE.md | COMPLETED AND VERIFIED | |

## Rubric evidence

| Criterion | Marks | Evidence | Status |
|---|---:|---|---|
| Dataset and degradation design | 10 | FUNSD qualitative set; NIST clean pairs; source split and manifests | Completed with explicit dataset provenance and rights notes |
| Intensity and histogram processing | 15 | src/intensity.py, src/histogram.py, Experiment 1 | COMPLETED AND VERIFIED |
| Spatial filtering and from-scratch implementation | 20 | src/spatial_filters.py, tests, comparison output | COMPLETED AND VERIFIED |
| Frequency-domain processing | 15 | src/frequency_filters.py, Experiment 3 | COMPLETED AND VERIFIED |
| Controlled evaluation and interpretation | 15 | Five experiment CSVs, figures, report | Full-reference metrics use clean NIST pages; FUNSD has qualitative review only |
| Reproducibility and working pipeline | 5 | README, scripts, GUI and outputs | COMPLETED AND VERIFIED |
| Individual practical defense | 20 | Defense guide | Guide provided; student performance not assessed |
| Total | 100 | No score assigned | Not assessed |
