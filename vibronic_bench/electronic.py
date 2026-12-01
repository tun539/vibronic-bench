"""H2 in a contracted Gaussian basis, with distances in Å and energies in hartree."""

from itertools import product
from math import pi, sqrt

import numpy as np
from scipy.constants import physical_constants
from scipy.special import hyp1f1

BOHR_ANGSTROM = physical_constants["Bohr radius"][0] * 1e10
EXPONENTS = np.array([3.42525091, 0.62391373, 0.16885540])
COEFFICIENTS = np.array([0.15432897, 0.53532814, 0.44463454])


def _pair(a, b):
    """Gaussian product theorem for two contracted s functions on the bond axis."""
    alpha, beta = EXPONENTS[:, None], EXPONENTS[None, :]
    power = alpha + beta
    reduced = alpha * beta / power
    center = (alpha * a + beta * b) / power
    weights = COEFFICIENTS * (2 * EXPONENTS / pi) ** 0.75
    weight = np.outer(weights, weights) * np.exp(-reduced * (a - b) ** 2)
    overlap = (pi / power) ** 1.5
    return power.ravel(), center.ravel(), weight.ravel(), overlap, reduced


def energies(distance):
    """Return RHF and full-CI ground-state total energies (including nuclear repulsion)."""
    if not np.isfinite(distance) or not 0.2 <= distance <= 10:
        raise ValueError("H2 distance must be between 0.2 and 10 angstrom.")
    centers = [0.0, distance / BOHR_ANGSTROM]
    pairs = {}
    overlap = np.empty((2, 2))
    core = np.empty_like(overlap)
    eri = np.empty((2, 2, 2, 2))
    for i, j in product(range(2), repeat=2):
        a, b = centers[i], centers[j]
        p, x, w, s, mu = _pair(a, b)
        pairs[i, j] = p, x, w
        overlap[i, j] = w @ s.ravel()
        kinetic = (mu * (3 - 2 * mu * (a - b) ** 2) * s).ravel()
        # Boys F0(t) = 1F1(1/2; 3/2; -t), including its finite limit at t=0.
        attraction = sum(2 * pi / p * hyp1f1(0.5, 1.5, -p * (x - c) ** 2) for c in centers)
        core[i, j] = w @ (kinetic - attraction)
    for (i, j), (p, x, w) in pairs.items():
        for (k, l_idx), (q, y, v) in pairs.items():
            pq = p[:, None] * q
            total = p[:, None] + q
            t = pq / total * (x[:, None] - y) ** 2
            kernel = 2 * pi ** 2.5 * hyp1f1(0.5, 1.5, -t) / (pq * np.sqrt(total))
            eri[i, j, k, l_idx] = w @ kernel @ v
    # Symmetry fixes the bonding / antibonding molecular orbitals at every R.
    g = np.array([1.0, 1.0]) / sqrt(2 * (overlap[0, 0] + overlap[0, 1]))
    u = np.array([1.0, -1.0]) / sqrt(2 * (overlap[0, 0] - overlap[0, 1]))

    def repulsion(a, b):
        return np.einsum("i,j,k,l,ijkl", a, b, a, b, eri)

    diagonal = [2 * (orb @ core @ orb) + repulsion(orb, orb) for orb in (g, u)]
    coupling = repulsion(g, u)
    matrix = np.array([[diagonal[0], coupling], [coupling, diagonal[1]]])
    nuclear = 1 / centers[1]
    return float(diagonal[0] + nuclear), float(np.linalg.eigvalsh(matrix)[0] + nuclear)

