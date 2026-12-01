"""Independent ASE geometry and PySCF RHF/FCI audit of the builtin engine."""

import numpy as np
from ase import Atoms
from pyscf import fci, gto, lib, scf

from vibronic_bench.electronic import energies


def main():
    lib.num_threads(1)
    for distance in (0.50, 0.74, 1.50, 2.50):
        atoms = Atoms("H2", positions=[(0, 0, 0), (0, 0, distance)])
        molecule = gto.M(atom=list(zip(atoms.get_chemical_symbols(), atoms.positions)),
                         unit="Angstrom", basis="sto-3g", spin=0, charge=0, verbose=0)
        mean_field = scf.RHF(molecule).run()
        if not mean_field.converged:
            raise RuntimeError(f"RHF did not converge at {distance} Å")
        ci_energy = fci.FCI(mean_field).kernel()[0]
        error = np.abs(np.array(energies(distance)) - [mean_field.e_tot, ci_energy])
        print(f"{distance:.2f} Å | RHF {error[0]:.2e} Eh | FCI {error[1]:.2e} Eh")
        np.testing.assert_allclose(error, 0, atol=2e-7, rtol=0)


if __name__ == "__main__":
    main()

