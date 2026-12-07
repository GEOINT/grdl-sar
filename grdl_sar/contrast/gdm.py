# -*- coding: utf-8 -*-
"""
Generalized Density Mapping (GDM) — SAR contrast remap.

Migrated from ``grdl.contrast.density.GDM`` into ``grdl_sar.contrast``.
Uses SAR graze angle, terrain slope angle, and spectral taper weighting
(``uniform`` / ``taylor``) to compute data-driven density cutoffs.

Author
------
Duane Smalley
170194430+DDSmalls@users.noreply.github.com

License
-------
MIT License
Copyright (c) 2024 geoint.org
See LICENSE file for full text.
"""

from typing import Annotated, Any, Optional

import numpy as np

from grdl.image_processing.base import ImageTransform
from grdl.image_processing.params import Desc, Range
from grdl.image_processing.versioning import processor_tags, processor_version
from grdl.vocabulary import ImageModality as IM, ProcessorCategory as PC


def _amplitude_to_density(
    data: np.ndarray,
    dmin: float,
    mmult: float,
    data_mean: Optional[float],
    eps: float = 1e-5,
) -> np.ndarray:
    """Mangis 1994 amplitude -> density (output range 0-255)."""
    amplitude = np.abs(data)
    if np.all(amplitude == 0):
        return amplitude.astype(np.float64)

    if not data_mean:
        finite = amplitude[np.isfinite(amplitude)]
        data_mean = float(np.mean(finite)) if finite.size else 0.0

    c_l = 0.8 * data_mean
    c_h = mmult * c_l
    slope = (255.0 - dmin) / np.log10(c_h / c_l)
    constant = dmin - (slope * np.log10(c_l))
    return slope * np.log10(np.maximum(amplitude, eps)) + constant


@processor_version("1.0.0")
@processor_tags(
    modalities=[IM.SAR],
    category=PC.ENHANCE,
    description="Generalized Density Mapping with graze/slope-aware cutoffs.",
)
class GDM(ImageTransform):
    """Density remap with image-specific SAR cutoffs (sarpy ``GDM``).

    Computes per-image low/high cutoffs from ``data_mean``,
    ``data_median``, ``graze_deg`` and ``slope_deg``, then applies the
    Mangis density mapping with those cutoffs (``dmin=30``,
    ``mmult = c_h / c_l``). Result divided by 255 -> ``[0, 1]``.
    """

    graze_deg: Annotated[
        float, Range(min=0.0, max=90.0),
        Desc("Graze angle in degrees"),
    ] = 30.0
    slope_deg: Annotated[
        float, Range(min=-90.0, max=90.0),
        Desc("Slope angle in degrees"),
    ] = 0.0
    weighting: Annotated[
        str, Desc("Taper weighting (uniform|taylor)"),
    ] = "uniform"

    def __init__(
        self,
        graze_deg: float = 30.0,
        slope_deg: float = 0.0,
        weighting: str = "uniform",
    ) -> None:
        self.graze_deg = float(graze_deg)
        self.slope_deg = float(slope_deg)
        self.weighting = weighting.lower()

    def _cutoff_values(
        self, data_mean: float, data_median: float,
    ) -> tuple[float, float]:
        """Replicates the sarpy GDM cutoff math."""
        c3 = {"taylor": 1.33, "uniform": 1.23}.get(self.weighting, 1.33)
        w1 = {"taylor": 0.77, "uniform": 0.77}.get(self.weighting, 0.77)
        w2 = -0.0422
        w5 = -1.95
        graze_rad = np.radians(self.graze_deg)
        slope_rad = np.radians(self.slope_deg)

        a1 = data_median
        a2 = np.sin(graze_rad) / np.cos(slope_rad)
        a5 = np.log10(data_median / data_mean)
        cl_init = a1 * w1
        ch_init = a1 * 10.0 ** (c3 + w2 * a2 + w5 * a5)
        r_min = 24.0
        r_max = 40.0
        r = 20.0 * np.log10(ch_init / cl_init)
        if r < r_min:
            beta = 10.0 ** ((r - r_min) / 40.0)
        elif r > r_max:
            beta = 10.0 ** ((r - r_max) / 40.0)
        else:
            beta = 1.0
        cl = cl_init * beta
        ch = ch_init / beta
        return float(cl), float(ch)

    def apply(self, source: np.ndarray, **kwargs: Any) -> np.ndarray:
        """Apply GDM remap."""
        amplitude = np.abs(source) if np.iscomplexobj(source) else source
        amplitude = np.asarray(amplitude)
        finite = amplitude[np.isfinite(amplitude)]
        if finite.size == 0:
            return np.zeros(amplitude.shape, dtype=np.float32)

        data_mean = kwargs.get("data_mean")
        if data_mean is None:
            data_mean = float(np.mean(finite))
        data_median = kwargs.get("data_median")
        if data_median is None:
            data_median = float(np.median(finite))

        c_l, c_h = self._cutoff_values(data_mean, data_median)
        density = _amplitude_to_density(
            source,
            dmin=30.0,
            mmult=c_h / c_l,
            data_mean=c_l / 0.8,
        )
        return np.clip(density / 255.0, 0.0, 1.0).astype(np.float32)

