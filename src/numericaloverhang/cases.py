"""The referee cases, built by formula from TASK.md."""
import numpy as np

from .filter import Grid, VOID, PASSIVE, forward, backward, unsupported


def _kinds(size, void, passive):
    k = np.zeros(size, int)
    k[list(void)] = VOID
    k[list(passive)] = PASSIVE
    return k


def _rho(size, scale, off):
    e = np.arange(size)
    return off + scale * (0.5 + 0.5 * np.sin(1.3 * e + 0.7))


def _g(size):
    e = np.arange(size)
    return -(0.1 + np.cos(0.9 * e) ** 2)


def _stair(build):
    grid = Grid.plate(10, 6, build)
    rho = np.zeros((10, 6))
    for j in range(6):
        rho[: min(1 + 2 * j, 9) + 1, j] = 1.0
    return grid, rho.ravel()


def _build():
    c = {}
    for b in ("up", "down", "left", "right"):
        grid = Grid.plate(7, 6, b, _kinds(42, [20], [27]))
        c[f"plate_7x6_{b}"] = (grid, _rho(42, 0.7, 0.25))
        c[f"plate_7x6_{b}_low"] = (Grid.plate(7, 6, b), _rho(42, 0.02, 0.0))
    for a in range(3):
        for tag, rev in (("fwd", False), ("rev", True)):
            c[f"box_4x5x3_a{a}_{tag}"] = (Grid.box((4, 5, 3), a, rev, _kinds(60, [17], [31])), _rho(60, 0.7, 0.25))
    c["box_6x5x7_a2_fwd_wide"] = (Grid.box((6, 5, 7), 2, False, _kinds(210, [40, 41], [100, 150])), _rho(210, 1.0, 0.0))
    c["box_5x4x6_a1_rev_low"] = (Grid.box((5, 4, 6), 1, True), _rho(120, 0.03, 0.0))
    c["plate_60x20_up"] = (Grid.plate(60, 20, "up"), _rho(1200, 1.0, 0.0))
    for b in ("up", "down", "left", "right"):
        c[f"stair_10x6_{b}"] = _stair(b)
    return c


CASES = _build()


def run(name):
    grid, rho = CASES[name]
    t = forward(grid, rho)
    grad = backward(grid, rho, t, _g(grid.size))
    return {"t": t.tolist(), "grad": grad.tolist(), "unsupported": unsupported(grid, rho > 0.5)}
