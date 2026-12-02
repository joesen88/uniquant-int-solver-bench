# Integer-Exact Packed Solver Benchmark (v0.1)

Reproducible side-by-side benchmarks comparing standard float64 stencil solvers (**1D Thermal Pipe** over 100,000 steps, **2D Chip Heat Grid** over 2,500 steps, and a **4-Channel Coupled Transport Core** over 100,000 steps) against a **64-bit packed integer-exact solver** (**1.74x–2.80x faster**, **3.77x–7.88x less memory**, **0 conservation drift**), backed by a machine-checked **Lean 4 proof (0 sorry)**.

## Measured Results (v0.1 — Single CPU Core, Pure Python Stdlib)

| Benchmark Case | Float64 Runtime | Int64 Runtime | Speedup | Memory Reduction | Float64 Drift | Int64 Drift |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Packed Multi-Channel Core (100k steps)** | 829.31 ms | **475.85 ms** | **1.74x** | **7.88x** (264 B vs 2,080 B) | 1.15e-08 | **0 (exact)** |
| **1D Thermal Pipe (100k steps)** | 358.10 ms | **167.20 ms** | **2.14x** | **3.94x** (528 B vs 2,080 B) | 1.15e-08 | **0 (exact)** |
| **2D Chip Heat Grid (2.5k steps)** | 230.80 ms | **82.50 ms** | **2.80x** | **3.77x** (2,312 B vs 8,712 B) | 0.00e+00 | **0 (exact)** |

## What We Specifically Did (v0.1)
1. **Exact Symmetric Integer Flux Exchange (0 Drift):** Every cell-to-cell transfer adds +d to one neighbor and subtracts -d from the other in integer arithmetic, eliminating cumulative IEEE-754 floating-point rounding drift.
2. **Reflection Symmetry Folding:** Mirror-symmetric domains are folded onto canonical half-grids (33 radial cells instead of 65 in 1D; 17x17 quadrant cells instead of 33x33 in 2D), avoiding redundant work without approximation.
3. **64-Bit Register Packing (4 x 16-bit):** Four 16-bit channels (mass, flux, energy, tag) are packed into a single 64-bit word (8 bytes per cell), cutting memory footprint by 3.77x–7.88x.
4. **Formal Verification in Lean 4 (0 sorry):** `ConservationProof.lean` proves exact total-sum conservation and lossless 64-bit pack/unpack roundtrips in the Lean 4 kernel.

## Quick Start (Zero External Dependencies)
- Run core benchmark: `python3 benchmark.py`
- Run multi-case suite: `python3 benchmarks_suite.py`
- Verify Lean 4 proof: `lean ConservationProof.lean`

## Real-World Applications
- **Long-Horizon Thermal & Battery Cell Modeling:** Eliminates cumulative floating-point energy drift over millions of time steps.
- **2D/3D Chip Hotspot & Cooling Grids:** Cuts state memory by 3.77x–7.88x using symmetry folding and 64-bit packed state words.
- **Embedded & Edge Control Guardrails:** Runs deterministically with zero FPU rounding variance across different CPU architectures.
