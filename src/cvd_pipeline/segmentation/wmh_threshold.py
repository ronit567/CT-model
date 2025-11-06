"""Classical intensity-based WMH segmentation fallback."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import SimpleITK as sitk
from scipy import ndimage as ndi

from cvd_pipeline.utils.io import save_nifti


def threshold_wmh(flair_path: Path, mask_path: Path, out_path: Path, zscore_threshold: float = 2.0) -> Path:
    """Segment WMH by z-score thresholding within the brain mask."""

    flair = sitk.ReadImage(str(flair_path))
    brain_mask = sitk.ReadImage(str(mask_path))

    flair_data = sitk.GetArrayFromImage(flair).astype(np.float32)
    mask_data = sitk.GetArrayFromImage(brain_mask).astype(bool)

    brain_values = flair_data[mask_data]
    mu = brain_values.mean()
    sigma = brain_values.std() + 1e-6
    zmap = (flair_data - mu) / sigma

    wmh_binary = (zmap > zscore_threshold).astype(np.uint8)
    wmh_binary = ndi.binary_opening(wmh_binary, structure=np.ones((3, 3, 3))).astype(np.uint8)
    wmh_binary *= mask_data.astype(np.uint8)

    out_image = sitk.GetImageFromArray(wmh_binary)
    out_image.CopyInformation(flair)
    sitk.WriteImage(out_image, str(out_path))
    return out_path
