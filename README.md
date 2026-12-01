# Integer-Exact Packed Solver Benchmark (`v0.1`)

Reproducible side-by-side benchmarks comparing standard `float64` stencil solvers against a **64-bit packed integer-exact solver** (`0` conservation drift), backed by a machine-checked **Lean 4 proof (`0 sorry`)**.

## Quick Start (Zero External Dependencies)
```bash
python3 benchmark.py
python3 benchmarks_suite.py
lean ConservationProof.lean
```

## Real-World Applications
- **Long-Horizon Thermal & Battery Cell Modeling:** Eliminates cumulative floating-point energy drift over millions of time steps.
- **2D/3D Chip Hotspot & Cooling Grids:** Cuts state memory by `3.9x–7.9x` using symmetry folding and `64-bit` packed state words.
- **Embedded & Edge Control Guardrails:** Runs deterministically with zero FPU rounding variance across different CPU architectures.
