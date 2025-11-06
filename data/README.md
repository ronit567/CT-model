This directory hosts sample subject data organised by pipeline stage:

- `raw/`: Original DICOM-to-NIfTI converted inputs (T1, FLAIR, T2).
- `interim/`: Optional space for manual QA outputs or intermediate artefacts.
- `processed/`: Pipeline outputs, one folder per subject.

The repository does not ship MRI data. Place your own volumes under `data/raw/<subject_id>/`.
