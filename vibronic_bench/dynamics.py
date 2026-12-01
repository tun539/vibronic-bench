"""Closed two-level, one-mode vibronic Hamiltonian following vertical preparation."""

import numpy as np
from scipy.constants import physical_constants

HBAR_EV_FS = physical_constants["reduced Planck constant in eV s"][0] * 1e15
MODE_EV = 0.16
GAP_EV = 0.18


def propagate(coupling, cutoff=12, times=None):
    """Excited-state population and total norm under exact finite-basis propagation."""
    if not np.isfinite(coupling) or coupling < 0:
        raise ValueError("Coupling must be finite and nonnegative (eV).")
    if not isinstance(cutoff, int) or not 2 <= cutoff <= 100:
        raise ValueError("Oscillator cutoff must be an integer between 2 and 100.")
    times = np.linspace(0, 100, 201) if times is None else np.asarray(times, dtype=float)
    if times.ndim != 1 or not len(times) or not np.all(np.isfinite(times)):
        raise ValueError("Provide a finite one-dimensional time grid (fs).")
    lower = np.diag(MODE_EV * np.arange(cutoff))
    raising = np.diag(np.sqrt(np.arange(1, cutoff)), -1)
    interaction = coupling * (raising + raising.T)
    hamiltonian = np.block([[lower, interaction], [interaction, lower + GAP_EV*np.eye(cutoff)]])
    energy, vectors = np.linalg.eigh(hamiltonian)
    # The prepared basis vector is |electronic excited, oscillator vacuum>.
    phase = np.exp(-1j * np.outer(energy, times) / HBAR_EV_FS)
    state = vectors @ (vectors[cutoff, :, None] * phase)
    probability = abs(state) ** 2
    return times, probability[cutoff:].sum(axis=0), probability.sum(axis=0)

