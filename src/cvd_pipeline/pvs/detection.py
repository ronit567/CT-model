"""Perivascular space detection using vesselness filters."""

from __future__ import annotations

from pathlib import Path

import nibabel as nib
import numpy as np
from skimage.filters import frangi
from skimage.morphology import remove_small_objects

from cvd_pipeline.config import PipelineConfig
from cvd_pipeline.utils.io import save_nifti
from cvd_pipeline.utils.logging import get_logger

log = get_logger(__name__)


def _frangi_response(volume: np.ndarray, config: PipelineConfig) -> np.ndarray:
    scale_range = config.pvs.frangi_scale_range
    response = frangi(
        volume,
        scale_range=scale_range,
        scale_step=(scale_range[1] - scale_range[0]) / max(config.pvs.frangi_scale_steps - 1, 1),
        alpha=0.5,
        beta=0.5,
        gamma=15,
        black_ridges=False,
    )
    response = np.nan_to_num(response, nan=0.0, posinf=0.0, neginf=0.0)
    return response.astype(np.float32)


def detect_pvs(t2_path: Path, mask_path: Path, out_dir: Path, config: PipelineConfig) -> dict[str, Path]:
    """Enhance and extract perivascular space candidates."""

    out_dir.mkdir(parents=True, exist_ok=True)
    t2_img = nib.load(str(t2_path))
    mask_img = nib.load(str(mask_path))

    t2_data = t2_img.get_fdata(dtype=np.float32)
    mask_data = mask_img.get_fdata().astype(bool)
    if not mask_data.any():
        log.warning("PVS mask is empty; using entire volume for filtering")
        mask_data = np.ones_like(mask_data, dtype=bool)

    log.info("Enhancing PVS via Frangi filter")
    response = _frangi_response(t2_data, config)
    response *= mask_data.astype(np.float32)

    resp_path = out_dir / "pvs_response.nii.gz"
    save_nifti(response, t2_img, resp_path)

    threshold = np.percentile(response[mask_data], 100 * (1 - config.pvs.response_threshold))
    binary = response >= threshold
    binary = remove_small_objects(binary, min_size=config.pvs.min_cluster_voxels)
    binary = binary.astype(np.uint8)

    bin_path = out_dir / "pvs_mask.nii.gz"
    save_nifti(binary, t2_img, bin_path)

    return {"response": resp_path, "mask": bin_path}
