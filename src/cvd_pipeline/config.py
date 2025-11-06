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

    cfg = PipelineConfig(
        work_dir=Path(data["work_dir"]),
        registration=RegistrationConfig(**data.get("registration", {})),
        wmh=WMHSegmentationConfig(
            **{
                **data.get("wmh", {}),
                "checkpoint_path": (
                    Path(data["wmh"]["checkpoint_path"]) if data.get("wmh", {}).get("checkpoint_path") else None
                ),
            }
        ),
        pvs=PVSConfig(**data.get("pvs", {})),
        matlab=MATLABConfig(
            **{
                **data.get("matlab", {}),
                "matlab_root": (
                    Path(data["matlab"]["matlab_root"]) if data.get("matlab", {}).get("matlab_root") else None
                ),
                "script_dir": (
                    Path(data["matlab"]["script_dir"]) if data.get("matlab", {}).get("script_dir") else None
                ),
            }
        ),
    )
    return cfg
