"""I/O utilities for reading and writing neuroimaging volumes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import nibabel as nib
import numpy as np


def load_nifti(path: Path) -> tuple[np.ndarray, nib.Nifti1Image]:
    """Load a NIfTI volume and return the array and nibabel object."""

    image = nib.load(str(path))
    data = image.get_fdata(dtype=np.float32)
    return data, image


def save_nifti(data: np.ndarray, reference_image: nib.Nifti1Image, out_path: Path) -> None:
    """Save an array as a NIfTI file using `reference_image` for affine/header."""

    out = nib.Nifti1Image(data.astype(np.float32), affine=reference_image.affine, header=reference_image.header)
    nib.save(out, str(out_path))


def ensure_dir(path: Path) -> Path:
    """Ensure that a directory exists and return it."""

    path.mkdir(parents=True, exist_ok=True)
    return path


def dump_json(data: dict[str, Any], path: Path) -> None:
    """Persist a JSON serializable structure."""

    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, sort_keys=True)
