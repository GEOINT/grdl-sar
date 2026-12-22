# Changelog

All notable changes to GRDL-SAR will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- **Wishart compatibility guide**: Updated `WishartFilter` to 2.0.2 with a
  corrected distance calculation, optional Numba acceleration, and a bounded
  NumPy distance buffer. Remove `min_weight_sum` from constructor arguments
  and saved workflows when upgrading the processor.
