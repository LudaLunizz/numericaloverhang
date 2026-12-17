# Specification

The layer filter exactly as numericaloverhang implements it. This is the description the code was written from.

## Grid, indexing, layers

A box of cells n = (nx, ny, nz); a plate is nz = 1. Cell (i, j, k) has flat index e = (i * ny + j) * nz + k
(0-based). Every array (design density rho, printed density t, gradients, kinds) is indexed by e.

The part is printed in layers along one axis A in {0, 1, 2} (0 = i, 1 = j, 2 = k), starting at index 0 of
that axis (`reverse = false`) or at its last index (`reverse = true`). Layer l (l = 0 .. n_A - 1) is the set
of cells whose A-index is l (or n_A - 1 - l when reversed). Layer 0 lies on the baseplate.

Plates also have named build directions, mapped as: `up` -> A = 1, forward; `down` -> A = 1, reversed;
`right` -> A = 0, forward; `left` -> A = 0, reversed.

The two other axes are "across" the layers. For A = 0 they are (1, 2); for A = 1 they are (0, 2); for
A = 2 they are (0, 1). The *support set* of a cell in layer l >= 1 is the cell with the same across-indices
in layer l - 1 plus those of its neighbours in layer l - 1 that differ by +-1 in exactly ONE across-index and
exist (no wrap-around, no diagonals). So in a box it is up to 5 cells (a cross); in a plate, where the
second across axis has length 1, it is up to 3 cells.

Every cell has a kind: Free, Void (always empty) or Passive (always solid).

## Constants and the smooth min / max

P = 40, EPS = 1e-4.

- smooth max of values v_1..v_m (used on printed densities of a support set): first clamp each v at 0
  from below (max(v, 0)); S = (sum v^P)^(1/P) if that sum is > 1e-300, else S = 0.
- smooth min of a and b: smin(a, b) = (a + b - sqrt((a - b)^2 + EPS)) / 2.

## Forward: printed density t

Visit the layers from 0 upward (inside a layer the order does not matter). For cell e in layer l:
- Void: t_e = 0. Passive: t_e = 1.
- Free in layer 0: t_e = rho_e (no clamp, no smoothing).
- Free in layer l >= 1: S = smooth max of t over its support set; t_e = max(0, smin(rho_e, S)).

## Backward: the exact adjoint

Input: rho, t = forward(rho), and g = d(objective)/d(t) per cell. Output: gx = d(objective)/d(rho) per cell,
treating rho as the only input (kinds fixed). This is reverse-mode differentiation of the forward sweep,
but these exact conventions must hold (they fix the numbers at kinks):

- Keep a running copy G of g. Visit the layers from the top layer down to 0.
- Void and Passive cells: gx_e = 0, and they pass nothing on (whatever was added to G at them is ignored).
- Free cell in layer 0: gx_e = G_e.
- Free cell in layer l >= 1: with a = rho_e, S = smooth max of t over its support set (as in forward),
  r = sqrt((a - S)^2 + EPS):
  - if smin(a, S) <= 0 (the clamp is active): gx_e = 0 and nothing is passed on;
  - else gx_e = G_e * (1 - (a - S) / r) / 2, and, only if S > 1e-12, each support cell s gets
    G_s += G_e * (1 + (a - S) / r) / 2 * (max(t_s, 0) / S)^(P - 1).

## Unsupported count

Input: a boolean "solid" per cell. Count the cells in layers l >= 1 that are solid while no cell of their
support set is solid. Layer 0 never counts. Kinds are ignored here. In the cases, solid = (rho > 0.5).

## The cases

Inputs per case are made by formula (e = flat index, 0-based):
- rho_e = off + scale * (0.5 + 0.5 * sin(1.3 e + 0.7)), unless the case says otherwise;
- g_e = -(0.1 + cos(0.9 e)^2).

| name | n | build | void cells | passive cells | scale | off |
|---|---|---|---|---|---|---|
| plate_7x6_{up,down,left,right} | (7,6,1) | named | 20 | 27 | 0.7 | 0.25 |
| plate_7x6_{up,down,left,right}_low | (7,6,1) | named | - | - | 0.02 | 0 |
| box_4x5x3_a{0,1,2}_{fwd,rev} (6 cases) | (4,5,3) | A, fwd = not reversed | 17 | 31 | 0.7 | 0.25 |
| box_6x5x7_a2_fwd_wide | (6,5,7) | A = 2 forward | 40, 41 | 100, 150 | 1 | 0 |
| box_5x4x6_a1_rev_low | (5,4,6) | A = 1 reversed | - | - | 0.03 | 0 |
| plate_60x20_up | (60,20,1) | up | - | - | 1 | 0 |
| stair_10x6_{up,down,left,right} | (10,6,1) | named | - | - | see below | |

Stair: rho = 0 except rho at (i, j) = 1 for every row j in 0..5 and every column i in 0..min(1 + 2 j, 9).

Each case records `t` (forward), `grad` (backward with g above) and `unsupported` (count with rho > 0.5).

## Reference data and the target

`reference_overhang.json` holds the outcomes of the Generative Design Engine plugin's `overhang.rs` (numbers only), keyed by case name:
`{"t": [...], "grad": [...], "unsupported": N}`.

Acceptance, per case: max_e |mine - ref| <= 1e-10 * (1 + |ref|) for both `t` and `grad`, and
`unsupported` equal. Report the worst deviation per case.

