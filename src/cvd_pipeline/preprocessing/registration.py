"""Rigid + affine registration using SimpleITK."""

from __future__ import annotations

from pathlib import Path

import SimpleITK as sitk


def _configure_registration(metric: str = "MI") -> sitk.ImageRegistrationMethod:
    registration_method = sitk.ImageRegistrationMethod()
    if metric == "CC":
        registration_method.SetMetricAsCorrelation()
    else:
        registration_method.SetMetricAsMattesMutualInformation(numberOfHistogramBins=50)
    registration_method.SetInterpolator(sitk.sitkLinear)
    registration_method.SetOptimizerAsGradientDescent(
        learningRate=1.0, numberOfIterations=200, convergenceMinimumValue=1e-6, convergenceWindowSize=10
    )
    registration_method.SetOptimizerScalesFromPhysicalShift()
    registration_method.SetShrinkFactorsPerLevel(shrinkFactors=[4, 2, 1])
    registration_method.SetSmoothingSigmasPerLevel(smoothingSigmas=[2, 1, 0])
    return registration_method


def rigid_affine_register(fixed_path: Path, moving_path: Path, out_path: Path, metric: str = "MI") -> Path:
    """Register `moving_path` to `fixed_path` using rigid + affine transforms."""

    fixed_image = sitk.ReadImage(str(fixed_path), sitk.sitkFloat32)
    moving_image = sitk.ReadImage(str(moving_path), sitk.sitkFloat32)

    registration_method = _configure_registration(metric)
    initial_transform = sitk.CenteredTransformInitializer(
        fixed_image, moving_image, sitk.Euler3DTransform(), sitk.CenteredTransformInitializerFilter.GEOMETRY
    )
    registration_method.SetInitialTransform(initial_transform, inPlace=False)
    registration_method.SetMetricSamplingPercentage(0.1, sitk.ImageRegistrationMethod.RANDOM)

    affine_transform = sitk.AffineTransform(3)
    registration_method.SetMovingInitialTransform(initial_transform)
    registration_method.SetInitialTransform(affine_transform, inPlace=False)

    final_transform = registration_method.Execute(fixed_image, moving_image)
    resampled = sitk.Resample(moving_image, fixed_image, final_transform, sitk.sitkLinear, 0.0, sitk.sitkFloat32)
    sitk.WriteImage(resampled, str(out_path))
    return out_path
