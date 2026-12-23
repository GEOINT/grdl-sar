# GRDL-SAR

`geoint.org` managed component catalog for Synthetic Aperture Radar (SAR), Polarimetric SAR (PolSAR), CFAR Detection, Sub-aperture Analysis, and Phase-History Image Formation built on the [`grdl`](../grdl/) framework.

## Included Components
- **[Filters (`grdl_sar.filters`)](grdl_sar/filters/README.md)**: `LeeFilter`, `ComplexLeeFilter`, `EnhancedLeeFilter`, `LeeSigmaFilter`, `RefinedLeeFilter`, `IDANFilter`, `WishartFilter`, `FrostFilter`, `KuanFilter`, `BoxcarFilter`, `PhaseGradientFilter`
- **Polarimetric Decompositions (`grdl_sar.decomposition`)**: `PauliDecomposition`, `DualPolHAlpha`, `FullPolHAalpha`, `FreemanDurden3C`, `Yamaguchi4C`, `TouziDecomposition`, `NeumannDecomposition`, `CompactPol*`, and scattering/coherency matrix transforms
- **Detectors (`grdl_sar.detection`)**: `CACFARDetector`, `GOCFARDetector`, `SOCFARDetector`, `OSCFARDetector`
- **Sub-aperture (`grdl_sar.subaperture`)**: `SublookDecomposition`, `MultilookDecomposition`, `DominanceFeatures`, `CSIProcessor`
- **Image Formation (`grdl_sar.image_formation`)**: `PolarFormatAlgorithm`, `StripmapPFA`, `RangeDopplerAlgorithm`, `FastBackProjection`

## WishartFilter 2.0.2

Wishart uses a symmetric Gaussian KL distance between locally compared
covariance or coherency matrices. It compares cached Cholesky factors of
diagonally loaded matrices, without explicit inverses or log determinants.
The center always has unit weight: remove `min_weight_sum` from constructor
arguments, call-time overrides, and saved workflows. `enl` remains deprecated
and does not affect filtering.

Install `grdl-sar[polsar]` to use cached Numba kernels. Small tiles run serially;
large tiles use parallel rows. The NumPy fallback processes pixel blocks with
an 8 MiB distance-buffer budget, excluding matrix and median/MAD temporaries.
If the scheduler already runs tiles concurrently, limit `NUMBA_NUM_THREADS`
before startup or use `numba.set_num_threads()` in each worker.

Use `kernel_size // 2` pixels of real neighboring data as a tile halo and crop
the halo after filtering. Reflection applies at the physical image boundary.
Inputs must be Hermitian within roundoff and positive definite after loading;
invalid matrices raise `ValidationError`. The filter averages the original
matrices, so positive semidefinite inputs can remain rank deficient.

## Catalog Auto-Discovery
`grdl-sar` exports a `catalog.yaml` generated from `@processor_version` and `@processor_tags` decorators and registers `[project.entry-points."grdl.catalogs"]` for automatic federation into `grdl-runtime`.

