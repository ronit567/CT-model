"""Skull stripping utilities."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import SimpleITK as sitk


def brain_extraction(
    input_path: Path, out_path: Path, mask_out_path: Optional[Path] = None, lower_threshold: float = 0.1
) -> tuple[Path, Path]:
    """Perform a lightweight skull stripping via Otsu and morphological refinement."""

    image = sitk.ReadImage(str(input_path))
    otsu = sitk.OtsuThreshold(image, 0, 1, 200)
    opening = sitk.BinaryMorphologicalOpening(otsu, [2] * image.GetDimension())
    closing = sitk.BinaryMorphologicalClosing(opening, [2] * image.GetDimension())
    mask = sitk.BinaryFillhole(closing)
    masked = sitk.Mask(image, mask)

    mask_path = mask_out_path or out_path.with_name(out_path.stem + "_mask.nii.gz")
    sitk.WriteImage(masked, str(out_path))
    sitk.WriteImage(mask, str(mask_path))
    return out_path, mask_path
