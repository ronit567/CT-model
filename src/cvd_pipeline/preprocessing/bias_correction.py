"""Bias field correction using SimpleITK's N4 algorithm."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import SimpleITK as sitk

from cvd_pipeline.utils.io import save_nifti


def n4_bias_correct(input_path: Path, out_path: Path, shrink_factor: int = 2, convergence: int = 50) -> Path:
    """Apply N4 bias-field correction to `input_path` and write to `out_path`."""

    image = sitk.ReadImage(str(input_path), sitk.sitkFloat32)
    mask_image = sitk.OtsuThreshold(image, 0, 1, 200)

    corrector = sitk.N4BiasFieldCorrectionImageFilter()
    corrector.SetMaximumNumberOfIterations([convergence] * 4)
    try:
        corrector.SetShrinkFactor(shrink_factor)
    except AttributeError:  # older SimpleITK
        pass
    corrected = corrector.Execute(image, mask_image)

    sitk.WriteImage(corrected, str(out_path))
    return out_path


def normalize_intensity(image_path: Path, out_path: Path) -> Path:
    """Z-score normalize the volume intensities."""

    image = sitk.ReadImage(str(image_path))
    array = sitk.GetArrayFromImage(image).astype(np.float32)
    mu = float(array.mean())
    sigma = float(array.std() + 1e-6)
    normalized = (array - mu) / sigma
    output = sitk.GetImageFromArray(normalized)
    output.CopyInformation(image)
    sitk.WriteImage(output, str(out_path))
    return out_path
