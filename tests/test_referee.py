import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
from check import compare  # noqa: E402
from numericaloverhang import Grid, forward, backward  # noqa: E402
from numericaloverhang.cases import CASES, run  # noqa: E402

REF = json.loads((ROOT / "reference_overhang.json").read_text())


@pytest.mark.parametrize("name", list(CASES))
def test_matches_reference(name):
    mine = run(name)
    c = compare(mine, REF[name])
    assert c["t"][1] and c["grad"][1], c
    assert mine["unsupported"] == REF[name]["unsupported"]


def test_case_sets_equal():
    assert set(REF) == set(CASES)


GRIDS = [Grid.plate(6, 5, b) for b in ("up", "down", "left", "right")] + [
    Grid.box((4, 3, 5), a, r) for a in range(3) for r in (False, True)
]


@pytest.mark.parametrize("grid", GRIDS, ids=lambda g: f"{g.n}-a{g.axis}-{'rev' if g.reverse else 'fwd'}")
def test_adjoint_matches_central_differences(grid):
    rng = np.random.default_rng(7)
    rho = rng.uniform(0.3, 0.9, grid.size)  # away from the clamp, so the sweep is smooth
    g = rng.uniform(-1, 1, grid.size)
    grad = backward(grid, rho, forward(grid, rho), g)
    h = 1e-6
    fd = np.empty(grid.size)
    for e in range(grid.size):
        up, dn = rho.copy(), rho.copy()
        up[e] += h
        dn[e] -= h
        fd[e] = (g @ forward(grid, up) - g @ forward(grid, dn)) / (2 * h)
    assert np.allclose(grad, fd, rtol=1e-6, atol=1e-8)


def _plate_up(cells, nx=12, ny=8):
    rho = np.zeros((nx, ny))
    for i, j in cells:
        rho[i, j] = 1.0
    grid = Grid.plate(nx, ny, "up")
    return grid, forward(grid, rho.ravel()).reshape(nx, ny)


def test_floating_island_not_printed():
    _, t = _plate_up([(i, j) for i in range(4, 8) for j in range(3, 6)])
    assert np.all(t == 0.0)


def test_45_degree_slope_prints_steeper_does_not():
    _, t = _plate_up([(j, j) for j in range(8)])
    assert all(t[j, j] > 0.9 for j in range(8))
    _, t = _plate_up([(2 * j, j) for j in range(6)])
    assert t[0, 0] == 1.0 and all(t[2 * j, j] < 1e-3 for j in range(1, 6))


@pytest.mark.parametrize("c", [0.0, 0.2, 0.5, 1.0, 1.7])
@pytest.mark.parametrize("grid", [Grid.plate(7, 6, "left"), Grid.box((4, 5, 3), 2, True)])
def test_printed_within_zero_and_rho(c, grid):
    t = grid.layers(forward(grid, np.full(grid.size, c)))[1:]
    assert np.all(t >= 0.0) and np.all(t <= c)
