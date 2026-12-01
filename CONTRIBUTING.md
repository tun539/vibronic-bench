# Contributing to Vibronic Bench

## Run a first change

Install an editable checkout with `python -m pip install -e ".[dev]"`. Run `python -m unittest discover -s tests -v` or `pytest -q`, then `ruff check .`. Regenerate the interactive example with `python -m vibronic_bench --out docs` after a scientific or template change. Open docs/index.html and check all three experiments, a budget change and the JSON export.

For a first PR, add a small physical invariant to tests/test_science.py. For example, compare the minimum of the computed bond scan against its immediate neighbours. Explain the quantity, units, relevant geometry and tolerance in your PR. Provide a command and observed value for a reviewer to reproduce. Open an issue before changing the CSV schema or an energy convention.

## Portfolio and GSoC 2027 preparation

This independent project supplies public work samples. A GSoC proposal should address an accepted mentoring organization's needs and follow that organization's contribution process. Program information: https://summerofcode.withgoogle.com/

| Proposed work | Deliverable | Acceptance evidence |
|---|---|---|
| Force validation | Extend the energy kernel with a bond-coordinate derivative; compare with PySCF gradient references | Sign convention documented, step-size convergence and error in eV/Å |
| Multi-system split | Load identified scans for several diatomics and hold one molecule out | Disjoint molecule IDs, model scope and per-system statistics |
| Open-system dynamics | Add one dephasing channel and compare against a closed-system limit | Trace, positivity and agreement with an independent QuTiP solution |
| R&D pilot | Evaluate equal-cost acquisition using a partner's representative scan | Prespecified error target, timed calculations and signed-off interpretation |

Suggested sequence for an application: reproduce the public benchmark, submit one upstream bug report or test with minimal reproduction, discuss a scoped deliverable with maintainers, and include measured results and merged contributions in the application. Do not imply a formal mentoring affiliation.

