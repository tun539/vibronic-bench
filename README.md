# Vibronic Bench

**How many expensive electronic-structure labels does a bond scan need?** Start with molecular hydrogen. Give a model 4, 8 or 12 full configuration interaction (FCI) energies, compare predictions with hidden geometries, then inspect where the model fails. A second experiment follows an electronic excitation coupled to one quantized vibration.

[Open the interactive workbench](https://tun539.github.io/vibronic-bench/) · [Download the source and offline demo](https://github.com/tun539/vibronic-bench/archive/refs/heads/main.zip) · [Methods and sources](METHODS.md) · [Contributor guide](CONTRIBUTING.md)

## Your first result

1. Open the workbench, or unzip the source and double-click **docs/index.html**. The complete report runs offline in a browser.
2. Under **Energy surface**, switch from 4 to 12 reference labels. Read the held-out mean absolute error and the largest error. Expand **Inspect plotted values** for exact energies.
3. Open **Label efficiency**. At four labels, evenly spaced sampling wins. At twelve, variance sampling wins on this scan. Export the JSON to inspect the selected indices, software versions and input checksum.

| Reference labels | Variance sampling + kernel, meV | Uniform sampling + kernel, meV | Same selected labels + linear correction, meV |
|---:|---:|---:|---:|
| 4 | 217.365 | 110.395 | 134.916 |
| 8 | 6.727 | 10.105 | 28.095 |
| 12 | 0.183 | 0.294 | 9.257 |

Mean absolute error on the same 25 interleaved test distances. All models have access to the inexpensive RHF baseline at every distance. The 51 FCI values were computed in advance for retrospective evaluation. These results measure interpolation for H₂ in one minimal basis. [Input CSV](docs/scan.csv) · [Machine-readable results](docs/report.json)

## Run the calculations

From this checkout, use a Python 3.10+ environment. On Windows, `py` can replace `python`.

```sh
git clone https://github.com/tun539/vibronic-bench.git
cd vibronic-bench
python -m pip install .
python -m vibronic_bench --out run
```

Open **run/index.html**. The output also contains the input CSV and a numerical JSON report. The core uses NumPy and SciPy. A CPU is sufficient. For a clean environment, create one with `python -m venv .venv` and activate it before installation.

### Bring a scan from your lab

Use a CSV containing total energies in hartree on a strictly increasing one-dimensional bond coordinate in ångströms. Both columns must use consistent geometries and energy conventions. Supply the system and calculation methods so colleagues can interpret the export.

```sh
python -m vibronic_bench --scan docs/scan.csv --system "H2" --method "RHF / FCI, STO-3G, total Eh" --budgets 4 8 12 --out replay
```

Required header: `distance_angstrom,baseline_eh,reference_eh`. Use at least seven geometries and choose budgets between two and the candidate-pool size. No upload or remote inference is involved. Keep confidential inputs and generated reports on your machine.

### Check against an independent quantum chemistry engine

```sh
python -m pip install ".[reference]"
python scripts/verify_reference.py
```

ASE constructs four molecular geometries. PySCF computes RHF and FCI. On the four geometries, the largest observed difference across RHF and FCI was 3.27 × 10⁻¹⁰ Eh. The audit fails above 2 × 10⁻⁷ Eh. [Independent run log](https://github.com/tun539/vibronic-bench/actions/runs/46679554223/job/142756795951). The vibronic lab separately reports population convergence and norm conservation. [Scientific validation workflow](https://github.com/tun539/vibronic-bench/actions/workflows/validate.yml)

## For research and R&D teams

Use the scan comparison to triage a proposed label budget before commissioning a larger calculation. Export the full run for peer review. Use the dynamics panel to teach how oscillator truncation affects electronic populations. Production decisions about materials require representative systems, independent splits and force validation. The pilot design and onboarding measurement plan specify the evidence to collect. [Pilot protocol](PILOT.md)

| Start here | What you can inspect or extend |
|---|---|
| `vibronic_bench/electronic.py` | Contracted Gaussian integrals, RHF and a symmetry-reduced FCI Hamiltonian |
| `vibronic_bench/learning.py` | Label acquisition, delta learning and three baselines |
| `vibronic_bench/dynamics.py` | Two-state oscillator model and time propagation |
| `vibronic_bench/cli.py`, `template.html` | CSV ingestion, provenance and offline interactive report |
| `tests/`, `scripts/verify_reference.py` | Regression, leakage, physics and cross-engine checks |

[Roadmap and GSoC-sized contributions](CONTRIBUTING.md) · [Cite this software](CITATION.cff) · [MIT license](LICENSE)
