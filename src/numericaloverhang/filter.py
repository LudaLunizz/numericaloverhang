"""Layer-by-layer printability filter: forward sweep, exact adjoint, unsupported count."""
import numpy as np

P = 40
EPS = 1e-4
FREE, VOID, PASSIVE = 0, 1, 2
NAMED = {"up": (1, False), "down": (1, True), "right": (0, False), "left": (0, True)}
# offsets inside a layer: own cell plus +-1 along exactly one across axis
OFFSETS = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))


class Grid:
    """Box of cells n = (nx, ny, nz) printed along axis A, optionally reversed."""

    def __init__(self, n, axis, reverse=False, kinds=None):
        self.n, self.axis, self.reverse = tuple(n), axis, reverse
        self.size = int(np.prod(self.n))
        self.kinds = np.zeros(self.size, int) if kinds is None else np.asarray(kinds, int)

    @classmethod
    def plate(cls, nx, ny, build, kinds=None):
        axis, rev = NAMED[build]
        return cls((nx, ny, 1), axis, rev, kinds)

    @classmethod
    def box(cls, n, axis, reverse=False, kinds=None):
        return cls(n, axis, reverse, kinds)

    def layers(self, flat):
        """View of a flat array as [layer, across1, across2] (writable for numpy arrays)."""
        v = np.moveaxis(flat.reshape(self.n), self.axis, 0)
        return v[::-1] if self.reverse else v


def _support_stack(prev):
    """(5, a, b) values of the support set of every cell of a layer; missing cells are 0."""
    a, b = prev.shape
    pad = np.zeros((a + 2, b + 2))
    pad[1:-1, 1:-1] = prev
    return np.stack([pad[1 + dx:1 + dx + a, 1 + dy:1 + dy + b] for dx, dy in OFFSETS])


def _smax(stack):
    s = np.sum(np.maximum(stack, 0.0) ** P, axis=0)
    out = np.zeros_like(s)
    big = s > 1e-300
    out[big] = s[big] ** (1.0 / P)
    return out


def _smin(a, b):
    return (a + b - np.sqrt((a - b) ** 2 + EPS)) / 2


def forward(grid, rho):
    rho = np.asarray(rho, float)
    t = np.empty(grid.size)
    T, R, K = grid.layers(t), grid.layers(rho), grid.layers(grid.kinds)
    for l in range(T.shape[0]):
        if l == 0:
            val = R[0].copy()
        else:
            val = np.maximum(0.0, _smin(R[l], _smax(_support_stack(T[l - 1]))))
        T[l] = np.where(K[l] == VOID, 0.0, np.where(K[l] == PASSIVE, 1.0, val))
    return t


def backward(grid, rho, t, g):
    rho = np.asarray(rho, float)
    G = np.array(g, float)
    gx = np.zeros(grid.size)
    GL, GX, R, T, K = (grid.layers(x) for x in (G, gx, rho, t, grid.kinds))
    for l in range(GL.shape[0] - 1, -1, -1):
        free = K[l] == FREE
        if l == 0:
            GX[0] = np.where(free, GL[0], 0.0)
            continue
        a, tp = R[l], T[l - 1]
        S = _smax(_support_stack(tp))
        d = a - S
        r = np.sqrt(d ** 2 + EPS)
        live = free & (_smin(a, S) > 0)
        GX[l] = np.where(live, GL[l] * (1 - d / r) / 2, 0.0)
        c = np.where(live & (S > 1e-12), GL[l] * (1 + d / r) / 2, 0.0)
        Ssafe = np.where(S > 1e-12, S, 1.0)
        m, n = tp.shape
        tpad = np.zeros((m + 2, n + 2))
        tpad[1:-1, 1:-1] = np.maximum(tp, 0.0)
        gpad = np.zeros((m + 2, n + 2))
        for dx, dy in OFFSETS:
            sl = (slice(1 + dx, 1 + dx + m), slice(1 + dy, 1 + dy + n))
            gpad[sl] += c * (tpad[sl] / Ssafe) ** (P - 1)
        GL[l - 1] += gpad[1:-1, 1:-1]
    return gx


def unsupported(grid, solid):
    S = grid.layers(np.asarray(solid, bool))
    count = 0
    for l in range(1, S.shape[0]):
        held = _support_stack(S[l - 1].astype(float)).max(axis=0) > 0
        count += int(np.sum(S[l] & ~held))
    return count
