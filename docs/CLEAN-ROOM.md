# numericaloverhang: notes

Clean-room referee of the layer (overhang) filter, written from the prose spec (docs/SPEC.md) and the maths only.

## Structure

- `src/numericaloverhang/filter.py`: `Grid` (box/plate, build axis, reverse, kinds) with `layers()`, a view of
  any flat array as `[layer, across1, across2]` (moveaxis + flip, so writes go straight into the flat array).
  The support set of every cell of a layer is a stack of 5 shifted copies of the zero-padded layer below
  (own cell, +-1 along each across axis); padding with 0 is harmless since values are clamped at 0 and 0^P = 0.
  `forward`, `backward` (top layer down, running copy G, scatter back with the same 5 shifts) and
  `unsupported` all loop over layers and vectorise inside a layer.
- `cases.py`: the 21 cases built by formula; `run(name)` gives `{"t", "grad", "unsupported"}`.
- `__main__.py`: `PYTHONPATH=src python -m numericaloverhang <case|all>` prints `{name: {...}}` as JSON.
- `check.py`: compares with `reference_overhang.json`, exit 0 only on full PASS.
- `tests/test_referee.py`: acceptance per case, plus own checks (adjoint vs central differences on 10 build
  setups, floating island, 45-degree vs steeper slope, 0 <= t <= rho for constant rho).

## Results (17 Dec 2026)

`check.py`: PASS on all 21 cases, first run, no changes needed. Worst deviations:
t <= 2.2e-16 everywhere; grad worst 9.95e-14 (plate_60x20_up), all others <= 4.2e-14. Unsupported counts
equal on every case. `pytest`: 44 passed.

## Files and sources read

- `TASK.md` (the task file: rules + the spec in docs/SPEC.md)
- `reference_overhang.json` (first 1.5 kB printed, then loaded by check.py)
- Nothing else: no other files on disk (not even the allowed simp-topopt / mma-referee), no web, no papers.
  The derivation is textbook chain rule on the spec's formulas.
