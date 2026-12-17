"""Compare every case with reference_overhang.json; exit 0 only on full PASS."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent / "src"))
from numericaloverhang.cases import CASES, run  # noqa: E402


def compare(mine, ref):
    """Worst |mine - ref| and whether every element is within 1e-10 * (1 + |ref|)."""
    out = {}
    for key in ("t", "grad"):
        m, r = np.array(mine[key]), np.array(ref[key])
        if m.shape != r.shape:
            out[key] = (np.inf, False)
            continue
        dev = np.abs(m - r)
        out[key] = (float(dev.max()), bool(np.all(dev <= 1e-10 * (1 + np.abs(r)))))
    return out


def main():
    ref = json.loads((Path(__file__).parent / "reference_overhang.json").read_text())
    ok_all = set(ref) == set(CASES)
    if not ok_all:
        print("case sets differ:", sorted(set(ref) ^ set(CASES)))
    for name in CASES:
        if name not in ref:
            continue
        mine = run(name)
        c = compare(mine, ref[name])
        same = mine["unsupported"] == ref[name]["unsupported"]
        ok = c["t"][1] and c["grad"][1] and same
        ok_all &= ok
        print(f"{name:26s} t {c['t'][0]:.2e}  grad {c['grad'][0]:.2e}  "
              f"unsupported {mine['unsupported']}/{ref[name]['unsupported']}  {'PASS' if ok else 'FAIL'}")
    print("PASS" if ok_all else "FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
