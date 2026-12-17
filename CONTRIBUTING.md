# Contributing

Issues and pull requests are welcome. This file is the setup and the exact
commands; the [README](README.md) says what numericaloverhang does.

## Setup

| Path | What it is |
|---|---|
| `src/numericaloverhang/filter.py` | the `Grid` (plate or box, build axis, kinds), `forward`, `backward`, `unsupported` |
| `src/numericaloverhang/cases.py` | the 21 reference cases and their runner |
| `src/numericaloverhang/__main__.py` | the command line |
| `tests/test_referee.py` | the reference cases, the adjoint against finite differences, printability checks |
| `check.py`, `reference_overhang.json` | compare the 21 cases with `overhang.rs` results |
| `docs/SPEC.md`, `docs/CLEAN-ROOM.md` | the filter as specified, and the clean-room record |

You need Python 3.10 or newer: `pip install -r requirements.txt pytest`.

numericaloverhang is clean-room code (see the README). Please only contribute code you
wrote yourself from the method, not code copied or translated from `AMfilter.m` or
any port of it.

## Before you open a pull request

These are what CI runs (`.github/workflows/`):

```sh
pip install -r requirements.txt pytest
python -m pytest -q
python check.py
```

## Conventions

- **GitHub Actions are pinned to a full commit SHA** with the version in a
  comment; Dependabot proposes updates.

## Issues and pull requests

Open an issue first for anything beyond a typo, saying what you want and why.
Work on a branch named `<issue number>-short-name`, and start the pull request
description with `Closes #<number>`. Wait for CI to be green; the maintainer
merges with a rebase (linear history).
