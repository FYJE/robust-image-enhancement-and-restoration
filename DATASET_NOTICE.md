# Dataset and large-file notice

This GitHub copy is a lightweight, reproducible submission package. It does **not** redistribute the project's full 459 MB image collection or the generated full-size image outputs. Omitting those files keeps the repository practical to download and avoids treating external source material as unrestricted redistributable content.

## Included here

- the complete source code, scripts, five experiments, tests, and requirements;
- all dataset manifests, frozen 20/10 split files, provenance notes, and license notice;
- one real degraded sample image in `sample_images/` for a quick GUI demonstration;
- actual result metrics, analysis files, final comparison figures, and the final DOCX/PDF report.

## Full-data reconstruction

The original project was evaluated with two documented sources:

- **FUNSD:** 199 naturally degraded document scans, recorded by `dataset/manifest.csv` and governed by `dataset/LICENSE_NOTICE.md`.
- **NIST SD6 (SFRS2):** 30 clean digital form pages, with a fixed 20-development / 10-held-out-test split documented in `dataset/clean_reference/manifest.csv` and `dataset/clean_reference/splits/source_split.csv`.

After creating the Python environment as described in `README.md`, obtain the source data only where the applicable terms permit it. Then run:

```powershell
.\.venv\Scripts\python.exe -m scripts.import_nist_sd6
.\.venv\Scripts\python.exe -m scripts.generate_degradations --seed 2026
.\.venv\Scripts\python.exe run_experiments.py
```

The scripts and manifests preserve the selected NIST files, the fixed split, degradation seed, parameters, and experiment configuration. The project does not claim that the omitted external datasets may be redistributed freely.
