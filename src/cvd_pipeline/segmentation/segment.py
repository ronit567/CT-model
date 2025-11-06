"""High-level WMH segmentation orchestrator."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import numpy as np
import torch
from scipy import ndimage as ndi

from cvd_pipeline.config import PipelineConfig
from cvd_pipeline.segmentation.wmh_threshold import threshold_wmh
from cvd_pipeline.segmentation.wmh_unet import load_model
from cvd_pipeline.utils.io import load_nifti, save_nifti
from cvd_pipeline.utils.logging import get_logger

log = get_logger(__name__)


def _run_unet(flair_path: Path, mask_path: Path, out_prob: Path, config: PipelineConfig) -> Path:
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = load_model(config.wmh.checkpoint_path, device=device)
    data, image = load_nifti(flair_path)
    mask, _ = load_nifti(mask_path)

    tensor = torch.from_numpy(data).unsqueeze(0).unsqueeze(0).to(device)
    with torch.no_grad():
        logits = model(tensor)
        probs = torch.sigmoid(logits)
    prob = probs.squeeze().cpu().numpy().astype(np.float32)
    prob *= mask.astype(np.float32)
    save_nifti(prob, image, out_prob)
    return out_prob


def _binarize_probability(prob_path: Path, out_path: Path, threshold: float, min_voxels: int) -> Path:
    prob, image = load_nifti(prob_path)
    binary = (prob >= threshold).astype(np.uint8)

    labeled, num = ndi.label(binary)
    cleaned = np.zeros_like(binary)
    for label in range(1, num + 1):
        component = labeled == label
        if component.sum() >= min_voxels:
            cleaned[component] = 1
    save_nifti(cleaned, image, out_path)
    return out_path


def segment_wmh(
    flair_path: Path,
    mask_path: Path,
    out_dir: Path,
    config: PipelineConfig,
    mode: Literal["unet", "threshold"] | None = None,
) -> dict[str, Path]:
    """Segment white matter hyperintensities according to configuration."""

    out_dir.mkdir(parents=True, exist_ok=True)
    result: dict[str, Path] = {}
    mode = mode or config.wmh.mode

    log.info("Running WMH segmentation with mode=%s", mode)
    if mode == "unet":
        prob_path = out_dir / "wmh_prob.nii.gz"
        mask_path = Path(mask_path)  # ensure Path type
        _run_unet(flair_path, mask_path, prob_path, config)
        bin_path = out_dir / "wmh_mask.nii.gz"
        from scipy.ndimage import label as nd_label  # local import to avoid heavy dependency at top

        _binarize_probability(prob_path, bin_path, config.wmh.probability_threshold, config.wmh.min_lesion_voxels)
        result.update({"probability": prob_path, "mask": bin_path})
    else:
        bin_path = out_dir / "wmh_mask.nii.gz"
        threshold_wmh(flair_path, mask_path, bin_path)
        result["mask"] = bin_path

    return result
