"""Quantitative summaries for detected PVS."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage as ndi

from cvd_pipeline.utils.io import load_nifti


@dataclass(slots=True)
class PVSSummary:
    total_voxels: int
    voxel_volume_mm3: float
    total_volume_ml: float
    count: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_voxels": self.total_voxels,
            "voxel_volume_mm3": self.voxel_volume_mm3,
            "total_volume_ml": self.total_volume_ml,
            "count": self.count,
        }


def summarize_pvs(mask_path: Path) -> PVSSummary:
    """Compute a basic summary of PVS detection results."""

    data, image = load_nifti(mask_path)
    voxel_volume = float(np.prod(image.header.get_zooms()))
    total_voxels = int(data.sum())
    total_volume_ml = total_voxels * voxel_volume / 1000.0
    labeled, num = ndi.label(data > 0)
    return PVSSummary(
        total_voxels=total_voxels,
        voxel_volume_mm3=voxel_volume,
        total_volume_ml=total_volume_ml,
        count=int(num),
    )
