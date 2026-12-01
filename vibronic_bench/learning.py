"""Fixed-budget delta learning on a single scan, with an untouched interpolation set."""

import numpy as np
from scipy.constants import physical_constants
from scipy.linalg import cho_factor, cho_solve

MEV_PER_HARTREE = 1000 * physical_constants["Hartree energy in eV"][0]
LENGTH_ANGSTROM = 0.40
RIDGE = 1e-8


def kernel(x, y):
    delta = (x[:, None] - y[None, :]) / LENGTH_ANGSTROM
    return np.exp(-0.5 * delta**2)


def benchmark(r, baseline, reference, budgets=(4, 8, 12)):
    """Train on the FCI-minus-RHF correction. Test labels are only read for scoring."""
    r, baseline, reference = (np.asarray(v, dtype=float) for v in (r, baseline, reference))
    if r.ndim != 1 or baseline.shape != r.shape or reference.shape != r.shape:
        raise ValueError("Provide three equally sized one-dimensional arrays.")
    if len(r) < 7 or not np.all(np.isfinite([r, baseline, reference])) or np.any(np.diff(r) <= 0):
        raise ValueError("Provide at least seven finite rows in strictly increasing distance.")
    pool = np.arange(0, len(r), 2)
    if pool[-1] != len(r) - 1:
        pool = np.append(pool, len(r) - 1)
    test = np.setdiff1d(np.arange(len(r)), pool)
    if any(b < 2 or b > len(pool) for b in budgets):
        raise ValueError(f"Label budgets must be between 2 and {len(pool)}.")
    gram = kernel(r, r)
    selected = [int(pool[0]), int(pool[-1])]
    runs = []
    for n in range(2, max(budgets) + 1):
        idx = np.array(selected)
        factor = cho_factor(gram[np.ix_(idx, idx)] + RIDGE * np.eye(n))
        cross = gram[:, idx]
        variance = np.maximum(0, 1 - np.sum(cross * cho_solve(factor, cross.T).T, axis=1))
        if n in budgets:
            delta = reference[idx] - baseline[idx]
            prediction = baseline + delta.mean() + cross @ cho_solve(factor, delta - delta.mean())
            ordered = np.argsort(r[idx])
            linear = baseline + np.interp(r, r[idx[ordered]], delta[ordered])
            uniform = pool[np.linspace(0, len(pool) - 1, n).round().astype(int)]
            uniform_delta = reference[uniform] - baseline[uniform]
            uniform_factor = cho_factor(gram[np.ix_(uniform, uniform)] + RIDGE * np.eye(n))
            weights = cho_solve(uniform_factor, uniform_delta - uniform_delta.mean())
            uniform_prediction = baseline + uniform_delta.mean() + gram[:, uniform] @ weights

            def mae(values):
                return float(np.abs(values[test] - reference[test]).mean() * MEV_PER_HARTREE)

            runs.append({
                "labels": n,
                "selected": selected.copy(),
                "prediction_eh": prediction.tolist(),
                "mae_mev": mae(prediction),
                "linear_mae_mev": mae(linear),
                "uniform_mae_mev": mae(uniform_prediction),
                "baseline_mae_mev": mae(baseline),
                "max_error_mev": float(np.max(abs(prediction[test] - reference[test])) * MEV_PER_HARTREE),
            })
        if n < max(budgets):
            remaining = np.setdiff1d(pool, idx)
            selected.append(int(remaining[np.argmax(variance[remaining])]))
    return {"test_indices": test.tolist(), "pool_indices": pool.tolist(), "runs": runs}
