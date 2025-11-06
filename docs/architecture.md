# Architecture Overview

The cerebrovascular disease (CVD) pipeline combines Python for data wrangling, segmentation, and PVS detection with MATLAB for quantitative analytics and reporting. This document outlines the high-level design.

## Data Flow

1. **Inputs**: T1-weighted, FLAIR, and T2-weighted MRI volumes for each subject are placed under `data/raw/<subject>/`.
2. **Python preprocessing** (`cvd_pipeline.preprocessing`):
   - Bias-field correction (`SimpleITK.N4`).
   - Skull stripping and intensity normalization.
   - Rigid/affine registration of T1/T2 onto FLAIR space.
3. **WMH Segmentation** (`cvd_pipeline.segmentation`):
   - Default: 3D U-Net (`torch`) producing voxel-wise probabilities.
   - Fallback: z-score thresholding within the brain mask.
4. **PVS Detection** (`cvd_pipeline.pvs`):
   - Frangi vesselness filter to enhance tubular structures.
   - Thresholding and small-object pruning for candidate masks.
5. **MATLAB analytics** (`matlab/quantification`):
   - Region-independent metrics (lesion counts, total volume).
   - PDF/CSV report summarising WMH and PVS burden.

Intermediate products are stored inside `data/processed/<subject>/` in modality-specific sub-folders (`preprocessed`, `wmh`, `pvs`).

## Orchestration

The Click-based CLI (`cvd_pipeline.cli`) accepts subject inputs and a YAML configuration. Internally the CLI calls `cvd_pipeline.pipeline.run_pipeline`, which sequentially invokes preprocessing, segmentation, detection, and MATLAB quantification. Outputs are gathered into a JSON manifest to simplify downstream integration.

MATLAB communication is performed via a `matlab -batch` call. If the MATLAB scripts are missing or disabled, the pipeline continues gracefully, yielding partial outputs and logging a warning.

## Configuration

The YAML config controls:

- Registration metric (Mutual Information vs Correlation).
- WMH segmentation mode, checkpoint path, probability threshold, minimum lesion size.
- PVS filter parameters (scale range, response threshold, cluster size).
- MATLAB settings (enable flag, script directory, engine timeout).

All outputs are written relative to `work_dir`, allowing users to isolate results per cohort or project.

## Extensibility

- Swap the WMH U-Net with institution-specific models by updating the checkpoint or extending `cvd_pipeline.segmentation`.
- Integrate atlas-based quantification by modifying MATLAB scripts to load parcellations and compute regional summaries.
- Additional biomarkers (e.g., lacunes, microbleeds) can plug into the Python pipeline by adding new sub-packages and exporting their metrics alongside WMH/PVS.
