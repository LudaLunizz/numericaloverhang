# numericaloverhang

Clean-room Python reference implementation of the additive-manufacturing layer filter (the "AM filter"
of Langelaar 2016, extended to 3D as in Langelaar 2017). It is used in topology optimisation to keep a
design printable without supports. MIT licensed: free for anyone to use, also commercially.

<img src="docs/demo.gif" width="860" alt="numericaloverhang printing a test design layer by layer: the 45 degree arm stays, the shallow arm, the flat shelf and the floating block are cut">

It is a *referee*: a second, independent implementation used to check the numbers of another one, the
`overhang.rs` module of the
[Generative Design Engine plugin for SolidCraft](https://github.com/LudaLunizz/Generative-design-plugin-for-SolidCraft).
It shares no code with that module and none with Langelaar's published `AMfilter.m` or any port of it.
Its siblings are [numericalmma](https://github.com/LudaLunizz/numericalmma),
[numericaltop](https://github.com/LudaLunizz/numericaltop),
[numericaltopo2d](https://github.com/LudaLunizz/numericaltopo2d) and
[numericaltopo3d](https://github.com/LudaLunizz/numericaltopo3d).

What the filter does: the part is printed in layers from a baseplate, and every cell can only be as
dense as the densest of the cells under it (the cell straight below and its face neighbours in the
layer below: 3 cells on a plate, a cross of 5 in a box). So no wall leans more than 45 degrees from the
build direction, and nothing floats. "Densest of" is a smooth maximum (P-norm, P = 40) and "only as
dense as" a smooth minimum, so the filter has an exact gradient:

```text
t = max(0, smin(rho, S)),   S = smax(t of the cells under it),   smin(a, b) = (a + b - sqrt((a - b)^2 + 1e-4)) / 2
```

Three functions: `forward` (printed density t from design density rho, a sweep from the baseplate up),
`backward` (its exact adjoint, a sweep from the top down) and `unsupported` (solid cells with nothing
solid under them). Cells can be Free, Void (always empty) or Passive (always solid). Every detail,
including the conventions at the kinks, is written out in [docs/SPEC.md](docs/SPEC.md).

## Install

```bash
python3 -m venv .venv
.venv/bin/pip install .
```

NumPy is the only dependency.

## Usage

Command line (runs one of the 21 reference cases, or all of them, and prints JSON
`{case: {t, grad, unsupported}}`):

```bash
numericaloverhang plate_7x6_up
numericaloverhang all
```

As a library:

```python
import numpy as np
from numericaloverhang import Grid, forward, backward, unsupported

grid = Grid.plate(5, 4, "up")        # 5 x 4 plate, baseplate at j = 0, built towards +j
rho = np.zeros(5 * 4)                # flat index e = i * ny + j
for i, j in [(0, 0), (1, 0), (2, 0), (3, 1), (0, 3)]:
    rho[i * 4 + j] = 1.0             # a base, one cell leaning 45 degrees, one floating cell

t = forward(grid, rho)               # printed density
print(t.reshape(5, 4).T[::-1].round(3))   # drawn with the baseplate at the bottom
grad = backward(grid, rho, t, -np.ones(20))   # d(objective)/d(rho) from d(objective)/d(t)
print(unsupported(grid, rho > 0.5))  # 1: the floating cell
```

prints

```text
[[0.    0.    0.    0.    0.   ]
 [0.    0.    0.    0.    0.   ]
 [0.    0.    0.    0.995 0.   ]
 [1.    1.    1.    0.    0.   ]]
1
```

The leaning cell prints (at 0.995, the smooth minimum's dip), the floating cell does not. A plate takes
the build directions `up`, `down`, `left`, `right`; a box is `Grid.box((nx, ny, nz), axis, reverse,
kinds)` with flat index `(i * ny + j) * nz + k`. `kinds` is an array of `FREE`, `VOID`, `PASSIVE`.

## Reference cases

`reference_overhang.json` holds the outcomes of `overhang.rs` (Generative Design Engine plugin, main
`3d6f7d2`) on 21 fixed cases, run as a black box through its public interface: plates in all four
build directions, boxes along every axis both ways, Void and Passive cells, low densities where the
clamp at 0 is active, a 60 x 20 plate and staircases. `python check.py` runs all of them and prints
the largest difference per case. All 21 match: printed density within 2.2e-16, gradient within 1e-13,
unsupported counts equal. The bar is 1e-10 (1 + |ref|). A full run takes under a second.

## Tests

```bash
pip install pytest
python -m pytest -q
```

The 21 cases against the reference, plus checks that need no reference: the adjoint against central
finite differences on 10 build setups (plates every direction, boxes every axis), a floating island is
not printed, a 45-degree slope prints and a steeper one does not, and the printed density stays within
[0, rho]. 44 tests, under a second.

## Clean room

The code was written by an AI coding agent in a separate sandbox. It worked from a written description
of the filter ([docs/SPEC.md](docs/SPEC.md)) and textbook calculus (reverse-mode chain rule). It did not
open `overhang.rs`, any other file of the plugin, or `AMfilter.m` or any port of it, and it did no web
searches. Its full tool-call transcript was checked afterwards for reads of those sources; there were
none.

The written description was prepared by someone who had read `overhang.rs`, so both implement the same
filter on purpose. That is what makes the numbers comparable. It also means numericaloverhang catches
coding mistakes in a layer filter, not a wrong choice of method. See [docs/CLEAN-ROOM.md](docs/CLEAN-ROOM.md)
for the agent's own record.

## Licence

Copyright © 2026 LudaLunizz.

MIT, see [LICENSE](LICENSE).

Contact: hello@ludalunizz.com.
