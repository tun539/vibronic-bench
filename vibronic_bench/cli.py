"""Command-line entry point and portable report serialization."""

import argparse
import csv
import hashlib
import io
import json
import platform
from importlib.resources import files
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import scipy

from . import __version__
from .dynamics import GAP_EV, MODE_EV, propagate
from .electronic import energies
from .learning import LENGTH_ANGSTROM, RIDGE, benchmark

COLUMNS = ("distance_angstrom", "baseline_eh", "reference_eh")


def builtin_scan():
    distances = np.round(np.linspace(0.5, 2.5, 51), 8)
    return np.array([(r, *energies(r)) for r in distances])


def scan_csv(rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(rows)
    return stream.getvalue()


def read_scan(raw):
    reader = csv.DictReader(io.StringIO(raw))
    if reader.fieldnames != list(COLUMNS):
        raise ValueError(f"Required CSV header is {','.join(COLUMNS)}.")
    rows = []
    for line, row in enumerate(reader, 2):
        try:
            if None in row:
                raise ValueError("extra column")
            rows.append([float(row[c]) for c in COLUMNS])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid numeric CSV row {line}.") from exc
    if len(rows) < 7 or any(row[0] <= 0 for row in rows):
        raise ValueError("Use at least seven rows and positive distances.")
    return np.array(rows)


def make_report(rows, budgets, system, method, raw):
    distance, base, ref = rows.T
    result = benchmark(distance, base, ref, budgets)
    traces = []
    for coupling in (0.0, 0.02, 0.05, 0.08):
        times, population, norm = propagate(coupling)
        _, refined, _ = propagate(coupling, cutoff=20, times=times)
        traces.append({
            "coupling_ev": coupling,
            "population": population.tolist(),
            "norm_drift": float(np.max(abs(norm - 1))),
            "cutoff_difference": float(np.max(abs(refined - population))),
        })
    return {
        "schema_version": 1, "system": system, "method": method,
        "software": {"vibronic_bench": __version__, "python": platform.python_version(),
                     "numpy": np.__version__, "scipy": scipy.__version__},
        "scan_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        "scan": dict(zip(COLUMNS, rows.T.tolist())),
        "learning": {**result, "kernel_length_angstrom": LENGTH_ANGSTROM, "ridge": RIDGE},
        "dynamics": {"mode_ev": MODE_EV, "gap_ev": GAP_EV, "cutoff": 12, "check_cutoff": 20,
                     "time_fs": times.tolist(), "traces": traces},
    }


def write_text(path, text):
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=path.parent,
                            delete=False) as tmp:
        tmp.write(text)
    Path(tmp.name).replace(path)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build a self-contained computational chemistry report.")
    parser.add_argument("--out", type=Path, default=Path("run"))
    parser.add_argument("--scan", type=Path, help="CSV with distance_angstrom,baseline_eh,reference_eh")
    parser.add_argument("--system", help="System label for a custom scan")
    parser.add_argument("--method", help="Methods, basis and energy convention for a custom scan")
    parser.add_argument("--budgets", type=int, nargs="+", default=[4, 8, 12])
    args = parser.parse_args(argv)
    if args.scan and not (args.system and args.method):
        parser.error("A custom scan requires --system and --method for provenance.")
    try:
        if args.scan:
            raw = args.scan.read_bytes().decode("utf-8")
            rows = read_scan(raw)
            system, method = args.system, args.method
        else:
            rows = builtin_scan()
            raw = scan_csv(rows)
            system, method = "Molecular hydrogen", "RHF and singlet FCI · STO-3G · total energies"
        report = make_report(rows, args.budgets, system, method, raw)
        payload = json.dumps(report, separators=(",", ":"), allow_nan=False)
        template = files("vibronic_bench").joinpath("template.html").read_text(encoding="utf-8")
        html = template.replace("__REPORT_JSON__", payload.replace("<", "\\u003c"))
        args.out.mkdir(parents=True, exist_ok=True)
        write_text(args.out / "scan.csv", raw)
        write_text(args.out / "report.json", json.dumps(report, indent=2, allow_nan=False) + "\n")
        write_text(args.out / "index.html", html)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"vibronic-bench: {exc}\n")
    print(f"Open {args.out / 'index.html'} in a browser.")
    for run in report["learning"]["runs"]:
        print(f"{run['labels']:>3} labels | test MAE {run['mae_mev']:.3f} meV")
