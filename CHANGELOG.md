# Changelog

## 0.1.2 (2026-12-25)

- The README now opens with a demo GIF of the solver. No change in the code.

## 0.1.1 (2026-12-22)

- README copyright line; no change in the code.

## 0.1.0 (2026-12-17)

- First release: clean-room referee of the additive-manufacturing layer filter (Langelaar 2016 / 2017):
  printed density by a layer sweep from the baseplate up, its exact adjoint, and the unsupported-cell count,
  on plates (named build directions) and boxes (any axis, either way), with Free / Void / Passive cells.
- 21 reference cases (`check.py`) matching `overhang.rs` of the Generative Design Engine plugin to 1e-13.
- Tests: the 21 cases, the adjoint against central differences on 10 build setups, a floating island,
  a 45-degree slope against a steeper one, printed density within [0, rho] (44 tests, under a second).
