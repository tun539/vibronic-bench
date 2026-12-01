# Methods and source map

## Electronic structure

The built-in system is neutral singlet H₂ at 51 distances from 0.50 to 2.50 Å in 0.04 Å steps, with fixed nuclei. The kernel evaluates analytic kinetic, electron–nuclear and electron–electron integrals over normalized primitive s Gaussians contracted into STO-3G functions. The Boys function uses SciPy's confluent hypergeometric function. Distances are converted to bohr using SciPy's physical constants.

Inversion symmetry determines the normalized bonding and antibonding orbitals g and u. In the even singlet sector the two configurations are |g²⟩ and |u²⟩. Each diagonal element is twice its orbital's one-electron integral plus its Coulomb repulsion. The off-diagonal element is (gu|gu). RHF uses the g² diagonal; FCI uses the lower eigenvalue. Both include 1/R nuclear repulsion. FCI is exact within this finite orbital basis. The restricted single determinant progressively loses correlation on stretching. A larger basis is needed for quantitative comparison with experiment.

At R = 0.74 Å the reference implementation gives −1.11675931 Eh (RHF) and −1.13728383 Eh (FCI). The independent audit uses coordinates built with ASE and all configurations in PySCF. Basis values and Gaussian formulas can be cross-checked in [this SCF reference](https://mochizuki-tus.github.io/QM_Textbook_EN/ch37_scf_roothaan_hall.html). [PySCF](https://pyscf.org/) · [Atomic Simulation Environment](https://ase-lib.org/)

## Label efficiency

Split ordered points into an even-index acquisition pool and an odd-index holdout. Reserve both endpoints for training, including the final endpoint of an even-length input. Start with the two endpoints, then query the pool point with the largest posterior variance under a unit-amplitude squared-exponential kernel (length 0.40 Å, diagonal regularizer 10⁻⁸). Fit FCI − RHF after centering the observed correction by its training mean. Report mean and maximum absolute energy errors in meV on untouched distances. This deterministic acquisition depends only on geometry. Variance ranks candidates and has no calibration in physical energy units.

Controls include uncorrected RHF, uniform sampling with the same kernel, and piecewise-linear interpolation on the variance-selected points. All receive the same inexpensive scan. Absolute budgets count supplied high-quality labels. The built-in experiment evaluates all reference values once to allow blind scoring. This is a retrospective simulation of acquisition. Results do not establish wall-clock savings for a laboratory, force accuracy, transfer to another molecule or extrapolation beyond the scanned interval.

## Electron–vibration dynamics

The initial condition represents vertical preparation of |e,0⟩. The single-mode model uses H = ℏω a†a + Δ |e⟩⟨e| + g (a + a†) σₓ, with ℏω = 0.16 eV and Δ = 0.18 eV. A common zero-point offset has no effect on population. Diagonalize the real symmetric matrix in a product basis and apply exp(−iEt/ℏ) from 0 to 100 fs at 0.5 fs intervals. Sum squared amplitudes over vibrational levels to obtain each electronic population.

Four coupling values from 0 to 0.08 eV are available. The report records maximum norm drift and maximum population difference between oscillator cutoffs of 12 and 20 states. Zero coupling is an analytic control. Parameters are illustrative. This experiment is independent of the H₂ scan and describes closed-system post-excitation dynamics. It omits a laser pulse, solvent and bath, and runs on a classical computer.

## How the four source ideas enter the project

| Source | Design choice here | Boundary |
|---|---|---|
| [University of Tokyo, Quantum chemistry for quantum computers](https://www.u-tokyo.ac.jp/adm/uci/en/projects/quantum/project_00025.html) | Use a first-principles baseline and independent reference engine to judge a numerical result. | The Tokyo project also studies magnetic materials. This release benchmarks H₂. |
| [Eipgen, Atomistic ML for Computational Chemistry](https://github.com/Eipgen/Atomistic-Machine-Learning-for-Computational-Chemistry) | Make representation, target and domain explicit for one auditable atomistic energy model. | The descriptor is one internuclear distance. The catalogue is a source of method families. |
| [Zhang et al., npj Computational Materials (2026)](https://doi.org/10.1038/s41524-026-02023-y) | Compare errors at equal ab initio label budgets with a fixed held-out set. | This small molecular example uses a kernel model. The authors' materials, data and MLIP training results belong to their study. |
| [University of Sydney via Phys.org (2025)](https://phys.org/news/2025-05-quantum-simulation-captures-driven-chemical.html) and [Navickas et al., JACS](https://doi.org/10.1021/jacs.5c03336) | Show electronic populations over time and make the bosonic cutoff test visible. | The original work used trapped-ion hardware for molecular dynamics. Our pedagogical Hamiltonian has generic parameters. |

The scan and time traces were generated from the equations in this repository. No experimental observations or training sets from these sources were imported.

