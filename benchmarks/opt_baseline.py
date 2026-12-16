#!/usr/bin/env python3
"""Performance baseline probe for python-varname (optimization baseline, task t_322e8182).

Read-only measurement harness; it does not modify library source.

Reproduce:
    uv run --no-sync python benchmarks/opt_baseline.py --json -            # full probe
    uv run --no-sync python benchmarks/opt_baseline.py --json baseline.json

Measures
--------
1. cold_import: wall time of a fresh interpreter running `python -c "import varname"`,
   interleaved with `python -c "pass"` to separate interpreter startup from the import,
   median of --runs (default 5).
2. cache_eval (only when the package exposes a representative pure call, PROBE_KIND ==
   "pure_call"): one callable evaluated on the *same* input in one process - the first
   call vs the median of --repeats (default 9) subsequent calls. This records the
   "pure function re-evaluated on the same input" pattern that memoization targets:
   first_over_repeat_ratio is the headroom a perfect cache would recover.
   PROBE_KIND == "import_only" means no stable pure callable was identified for this
   package; only the import metric is recorded.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import subprocess
import sys
import time

MODULE = "varname"
PROBE_KIND = "pure_call"
PROBE_DESC = "nameof(x) on two fixed local variables"


def make_probe():
    from varname import nameof

    x = 123
    y = "abc"

    def call():
        return nameof(x), nameof(y)

    return call


def cold_import(module, runs):
    exe = sys.executable
    startup, imports = [], []
    for _ in range(runs):
        t0 = time.perf_counter()
        subprocess.run([exe, "-c", "pass"], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        startup.append(time.perf_counter() - t0)
        t0 = time.perf_counter()
        subprocess.run([exe, "-c", f"import {module}"], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        imports.append(time.perf_counter() - t0)

    def stats(xs):
        return {"median": round(statistics.median(xs), 6), "min": round(min(xs), 6),
                "max": round(max(xs), 6), "runs": [round(x, 6) for x in xs]}

    s, i = stats(startup), stats(imports)
    return {"command": f'python -c "import {module}"', "python": exe, "runs": runs,
            "startup_seconds": s, "import_seconds": i,
            "import_delta_median_seconds": round(i["median"] - s["median"], 6)}


def cache_eval(probe, repeats):
    t0 = time.perf_counter()
    probe()
    first = time.perf_counter() - t0
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        probe()
        times.append(time.perf_counter() - t0)
    med = statistics.median(times)
    return {"first_call_seconds": round(first, 6),
            "repeat_call_seconds_median": round(med, 6),
            "repeat_call_seconds_min": round(min(times), 6),
            "repeat_call_seconds_max": round(max(times), 6),
            "repeats": repeats,
            "repeat_runs": [round(t, 6) for t in times],
            "first_over_repeat_ratio": round(first / med, 3) if med > 0 else None}


def env_info():
    cpu = ""
    try:
        with open("/proc/cpuinfo") as fh:
            for line in fh:
                if line.lower().startswith("model name"):
                    cpu = line.split(":", 1)[1].strip()
                    break
    except OSError:
        pass
    return {"python_version": sys.version.split()[0], "python_executable": sys.executable,
            "platform": platform.platform(), "cpu_model": cpu, "cpu_count": os.cpu_count(),
            "in_wsl": bool(os.environ.get("WSL_DISTRO_NAME")),
            "wsl_distro": os.environ.get("WSL_DISTRO_NAME"),
            "kernel": platform.release()}


def main():
    ap = argparse.ArgumentParser(add_help=True, description="Baseline probe for python-varname")
    ap.add_argument("--runs", type=int, default=5, help="fresh-interpreter samples for cold import")
    ap.add_argument("--repeats", type=int, default=9, help="repeat calls for the cache probe")
    ap.add_argument("--json", default=None, help="write JSON to this file ('-' = stdout)")
    ap.add_argument("--import-only", action="store_true", help="skip the cache probe")
    args = ap.parse_args()
    out = {"module": MODULE, "probe_kind": PROBE_KIND, "probe_desc": PROBE_DESC,
           "environment": env_info()}
    out["cold_import"] = cold_import(MODULE, args.runs)
    if PROBE_KIND == "pure_call" and not args.import_only:
        out["cache_eval"] = cache_eval(make_probe(), args.repeats)
    text = json.dumps(out, indent=2)
    if args.json and args.json != "-":
        with open(args.json, "w") as fh:
            fh.write(text + "\n")
    else:
        print(text)


if __name__ == "__main__":
    main()
