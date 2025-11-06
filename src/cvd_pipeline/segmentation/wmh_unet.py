"""Lightweight 3D U-Net definition for WMH segmentation."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import torch
import torch.nn as nn


class ConvBlock(nn.Module):
    def __init__(self, in_channels: int, out_channels: int):
        super().__init__()
        self.block = nn.Sequential(
            nn.Conv3d(in_channels, out_channels, kernel_size=3, padding=1),
            nn.InstanceNorm3d(out_channels),
            nn.ReLU(inplace=True),
            nn.Conv3d(out_channels, out_channels, kernel_size=3, padding=1),
            nn.InstanceNorm3d(out_channels),
            nn.ReLU(inplace=True),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.block(x)


class UpBlock(nn.Module):
    def __init__(self, in_channels: int, out_channels: int):
        super().__init__()
        self.up = nn.ConvTranspose3d(in_channels, out_channels, kernel_size=2, stride=2)
        self.conv = ConvBlock(in_channels, out_channels)

    def forward(self, x: torch.Tensor, skip: torch.Tensor) -> torch.Tensor:
        x = self.up(x)
        diff = skip.shape[-3:]
        x = nn.functional.pad(
            x,
            (
                0,
                diff[2] - x.shape[-1],
                0,
                diff[1] - x.shape[-2],
                0,
                diff[0] - x.shape[-3],
            ),
        )
        x = torch.cat([skip, x], dim=1)
        return self.conv(x)


class WMHUNet(nn.Module):
    """3D U-Net with four resolution levels."""

    def __init__(self, in_channels: int = 1, base_channels: int = 32):
        super().__init__()
        self.enc1 = ConvBlock(in_channels, base_channels)
        self.enc2 = ConvBlock(base_channels, base_channels * 2)
        self.enc3 = ConvBlock(base_channels * 2, base_channels * 4)
        self.enc4 = ConvBlock(base_channels * 4, base_channels * 8)

        self.pool = nn.MaxPool3d(kernel_size=2, stride=2)

        self.center = ConvBlock(base_channels * 8, base_channels * 16)

        self.up4 = UpBlock(base_channels * 16, base_channels * 8)
        self.up3 = UpBlock(base_channels * 8, base_channels * 4)
        self.up2 = UpBlock(base_channels * 4, base_channels * 2)
        self.up1 = UpBlock(base_channels * 2, base_channels)

        self.out_conv = nn.Conv3d(base_channels, 1, kernel_size=1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        e1 = self.enc1(x)
        e2 = self.enc2(self.pool(e1))
        e3 = self.enc3(self.pool(e2))
        e4 = self.enc4(self.pool(e3))

        center = self.center(self.pool(e4))

        d4 = self.up4(center, e4)
        d3 = self.up3(d4, e3)
        d2 = self.up2(d3, e2)
        d1 = self.up1(d2, e1)

        logits = self.out_conv(d1)
        return logits


def load_model(checkpoint_path: Optional[Path] = None, device: str = "cpu") -> WMHUNet:
    """Instantiate and optionally load a WMH U-Net model."""

    model = WMHUNet()
    model.to(device)
    if checkpoint_path and checkpoint_path.exists():
        state = torch.load(checkpoint_path, map_location=device)
        key = "state_dict" if "state_dict" in state else None
        model.load_state_dict(state[key] if key else state)
    model.eval()
    return model
