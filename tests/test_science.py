import unittest

import numpy as np

from vibronic_bench.cli import builtin_scan
from vibronic_bench.dynamics import propagate
from vibronic_bench.electronic import energies
from vibronic_bench.learning import benchmark


class ElectronicTests(unittest.TestCase):
    def test_hydrogen_at_074(self):
        np.testing.assert_allclose(energies(0.74), [-1.11675931, -1.13728383], atol=2e-7, rtol=0)

    def test_correlation_increases_on_stretching(self):
        near, far = (np.subtract(*energies(r)) for r in (0.74, 2.5))
        self.assertGreater(near, 0)
        self.assertGreater(far, near)

    def test_invalid_distance(self):
        for r in (0, float("nan"), -1):
            with self.assertRaises(ValueError):
                energies(r)


class LearningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = builtin_scan()

    def test_test_labels_do_not_change_predictions(self):
        r, base, ref = self.rows.T
        result = benchmark(r, base, ref)
        changed = ref.copy()
        changed[result["test_indices"]] += 10
        altered = benchmark(r, base, changed)
        for original, modified in zip(result["runs"], altered["runs"]):
            self.assertEqual(original["selected"], modified["selected"])
            self.assertEqual(original["prediction_eh"], modified["prediction_eh"])
            self.assertFalse(set(original["selected"]) & set(result["test_indices"]))
            self.assertEqual(len(set(original["selected"])), original["labels"])
            self.assertGreater(modified["mae_mev"], original["mae_mev"])

    def test_high_budget_and_baselines(self):
        run = benchmark(*self.rows.T)["runs"][-1]
        self.assertLess(run["mae_mev"], 0.5)
        self.assertGreaterEqual(run["max_error_mev"], run["mae_mev"])
        self.assertGreater(run["baseline_mae_mev"], run["mae_mev"])

    def test_invalid_budget_and_unsorted_grid(self):
        with self.assertRaises(ValueError):
            benchmark(*self.rows.T, budgets=(90,))
        with self.assertRaises(ValueError):
            benchmark(*self.rows[::-1].T)


class DynamicsTests(unittest.TestCase):
    def test_zero_coupling(self):
        _, pop, norm = propagate(0)
        np.testing.assert_allclose(pop, 1, atol=1e-12)
        np.testing.assert_allclose(norm, 1, atol=1e-12)

    def test_transfer_convergence_and_reversibility(self):
        t, pop, norm = propagate(0.08)
        _, refined, _ = propagate(0.08, 20, t)
        _, reverse, _ = propagate(0.08, 12, -t)
        self.assertAlmostEqual(pop[0], 1)
        self.assertLess(min(pop), 0.5)
        np.testing.assert_allclose(norm, 1, atol=1e-12, rtol=0)
        np.testing.assert_allclose(pop, refined, atol=5e-6, rtol=0)
        np.testing.assert_allclose(pop, reverse, atol=1e-12, rtol=0)
