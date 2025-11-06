"""Configuration models and helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, Optional

import yaml


SegmentationMode = Literal["unet", "threshold"]


@dataclass(slots=True)
class RegistrationConfig:
    stiffness: float = 1.0
    metric: Literal["MI", "CC"] = "MI"
    smoothing_sigma: float = 2.0


@dataclass(slots=True)
class WMHSegmentationConfig:
    mode: SegmentationMode = "unet"
    checkpoint_path: Optional[Path] = None
    probability_threshold: float = 0.5
    min_lesion_voxels: int = 20


@dataclass(slots=True)
class PVSConfig:
    frangi_scale_range: tuple[float, float] = (0.2, 2.0)
    frangi_scale_steps: int = 4
    response_threshold: float = 0.15
    min_cluster_voxels: int = 5


@dataclass(slots=True)
class MATLABConfig:
    enable: bool = True
    matlab_root: Optional[Path] = None
    script_dir: Optional[Path] = None
    engine_timeout: int = 120


@dataclass(slots=True)
class PipelineConfig:
    work_dir: Path
    registration: RegistrationConfig = field(default_factory=RegistrationConfig)
    wmh: WMHSegmentationConfig = field(default_factory=WMHSegmentationConfig)
    pvs: PVSConfig = field(default_factory=PVSConfig)
    matlab: MATLABConfig = field(default_factory=MATLABConfig)


def load_config(path: Path) -> PipelineConfig:
    """Load a YAML configuration file into a PipelineConfig."""

    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    wmh_data = data.get("wmh", {}).copy()
    if "checkpoint_path" in wmh_data and wmh_data["checkpoint_path"]:
        wmh_data["checkpoint_path"] = Path(wmh_data["checkpoint_path"])
    pvs_data = data.get("pvs", {}).copy()
    if "frangi_scale_range" in pvs_data:
        pvs_data["frangi_scale_range"] = tuple(pvs_data["frangi_scale_range"])
    matlab_data = data.get("matlab", {}).copy()
    if "matlab_root" in matlab_data and matlab_data["matlab_root"]:
        matlab_data["matlab_root"] = Path(matlab_data["matlab_root"])
    if "script_dir" in matlab_data and matlab_data["script_dir"]:
        matlab_data["script_dir"] = Path(matlab_data["script_dir"])

    cfg = PipelineConfig(
        work_dir=Path(data["work_dir"]),
        registration=RegistrationConfig(**data.get("registration", {})),
        wmh=WMHSegmentationConfig(**wmh_data),
        pvs=PVSConfig(**pvs_data),
        matlab=MATLABConfig(**matlab_data),
    )
    return cfg
