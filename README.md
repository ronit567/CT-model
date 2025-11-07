# Cerebrovascular Disease Imaging Pipeline

This repository contains a hybrid MATLAB–Python workflow for automated quantification of cerebrovascular disease (CVD) burden from multi-modal MRI. The pipeline targets two key biomarkers of cerebral small-vessel disease:

- **White matter hyperintensities (WMH)** extracted from FLAIR volumes.
- **Perivascular spaces (PVS)** highlighted on T2-weighted scans.

The system performs end-to-end processing, producing regional lesion metrics, quantitative PVS burden summaries, and standardized visual reports.

## High-level Capabilities

- Bias-field correction, skull stripping, and cross-modality registration (T1 ↔ FLAIR ↔ T2).
- WMH segmentation via deep-learning U-Net or fallback classical heuristics.
- Vesselness-driven PVS enhancement and candidate extraction.
- Quantification of lesion volume, counts, periventricular/deep distributions, and PVS density in anatomical regions (basal ganglia, centrum semiovale, etc.).
- MATLAB-driven visualization (3D renderings, axial overlays) and PDF/CSV report generation.

## Repository Layout

- `src/cvd_pipeline/`: Python package implementing preprocessing, segmentation interfacing, PVS detection, orchestration utilities, and reporting hooks.
- `matlab/`: MATLAB functions for registration refinement, quantitative analysis, visualization, and report compilation.
- `config/`: Sample configuration templates and region atlases.
- `data/`: Placeholder directories (`raw`, `interim`, `processed`) for organizing study inputs and intermediate outputs.
- `docs/`: Additional design notes, references, and protocol descriptions.
- `tests/`: Lightweight tests and smoke checks for Python components.

## Getting Started

### Python Environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
```

### MATLAB Setup

1. Add the `matlab` directory to your MATLAB path (`addpath(genpath('matlab'))`).
2. Ensure the Image Processing Toolbox and Signal Processing Toolbox are installed.
3. Configure the path to MATLAB in `config/pipeline.yaml` for Python ↔ MATLAB communication (if using `matlab.engine`).

## Running the Pipeline

```bash
python -m cvd_pipeline.cli run \
  --config config/pipeline.yaml \
  --subject-id SUBJ001 \
  --t1 data/raw/SUBJ001/T1.nii.gz \
  --flair data/raw/SUBJ001/FLAIR.nii.gz \
  --t2 data/raw/SUBJ001/T2.nii.gz
```

This command orchestrates the Python preprocessing, WMH segmentation, PVS detection, and invokes MATLAB for quantitative analysis and report synthesis. Outputs are written under `data/processed/<subject-id>`.

### Running Unit Tests

```bash
python -m unittest discover tests
```

Tests are lightweight smoke checks and will skip automatically if optional developer dependencies such as `pyyaml` or `click` are unavailable.

### Visualizing Results

After a run completes you can create a quick overlay PNG (FLAIR + WMH + PVS) with:

```bash
python -m cvd_pipeline.cli preview --subject-dir data/processed/SUBJ001
```

The image is saved to `data/processed/SUBJ001/reports/quicklook.png`. You can also open any of the generated NIfTI files (e.g., `preprocessed/flair_brain.nii.gz`, `wmh/wmh_mask.nii.gz`, `pvs/pvs_mask.nii.gz`) in ITK-SNAP, 3D Slicer, or FSLeyes for interactive inspection.

## Requirements

- Python ≥ 3.9
- MATLAB R2021a or newer
- FSL, ANTs, or equivalent command-line registration tool (optional but recommended)

Installed Python packages are listed in `requirements.txt`; optional extras for deep-learning-based WMH models live in `requirements-optional.txt`.

## Status

The repository currently provides scaffolded modules with detailed docstrings, algorithm stubs, and illustrative workflows. Replace stubbed sections with production-ready algorithms and integrate institution-specific models as needed.

## License

This project is released under the MIT License. See `LICENSE` for details.
