"""
    Author: Austin Moore
    Class: CS 665
    Project: Adaptive Cache Replacement Policies

    Evaluates Adaptive V3 evaluation windows across
    all experimental workloads.
"""

import csv
import random
import statistics
import subprocess
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

BUILD = ROOT / "scripts/build-adaptive-v3-optimization.sh"

BENCHMARK = ROOT / "scripts/benchmark-cache.py"

EXECUTABLE = ROOT / "workloads/build/cache-v3-optimization"

OUTPUT = ROOT / "results/optimization/v3"

WINDOWS = [250, 500, 1000, 2000, 5000, 10000]

OUTPUT.mkdir(parents=True, exist_ok=True)

random.Random(665).shuffle(WINDOWS)

results = []

raw_results = []


# Compile and evaluate each window configuration.

for window in WINDOWS:

    print(f"Testing V3 window: {window}", flush=True)

    build = subprocess.run(
        [str(BUILD), str(window)],
        cwd=ROOT,
        capture_output=True,
        text=True
    )

    if build.returncode != 0:

        print(build.stdout)
        print(build.stderr)

        raise RuntimeError("Compilation failed.")

    directory = OUTPUT / f"window_{window}"

    subprocess.run(
        [
            sys.executable,
            str(BENCHMARK),
            "1",
            str(EXECUTABLE),
            str(directory),
            "c"
        ],
        cwd=ROOT,
        check=True
    )

    with (directory / "benchmark_raw.csv").open() as file:

        group = list(csv.DictReader(file))

    if len(group) != 40:

        raise RuntimeError("Unexpected experiment count.")

    for row in group:

        if row["Policy"] != "c":

            raise RuntimeError("Incorrect replacement policy.")

        if int(row["Accesses"]) != 10000000:

            raise RuntimeError("Incorrect access count.")

        if int(row["Hits"]) + int(row["Misses"]) != 10000000:

            raise RuntimeError("Incorrect hit and miss counts.")

        raw_results.append({"Window": window, **row})

    fixed = [
        row for row in group
        if row["Workload"].startswith("fixed")
    ]

    mixed = [
        row for row in group
        if row["Workload"].startswith("mixed")
    ]

    results.append({
        "Window": window,
        "Runs": len(group),

        "AverageHitRate": statistics.mean(
            float(row["HitRate"]) for row in group
        ),

        "FixedHitRate": statistics.mean(
            float(row["HitRate"]) for row in fixed
        ),

        "MixedHitRate": statistics.mean(
            float(row["HitRate"]) for row in mixed
        ),

        "AverageInternalRuntime": statistics.mean(
            float(row["InternalRuntime"]) for row in group
        ),

        "AverageTotalRuntime": statistics.mean(
            float(row["TotalRuntime"]) for row in group
        ),

        "MixedTotalRuntime": statistics.mean(
            float(row["TotalRuntime"]) for row in mixed
        ),

        "AverageModelCycles": statistics.mean(
            int(row["ModelCycles"]) for row in group
        ),

        "AveragePolicySwitches": statistics.mean(
            int(row["PolicySwitches"]) for row in group
        )
    })


# Save raw experimental results.

raw_file = OUTPUT / "optimization_raw.csv"

with raw_file.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=raw_results[0].keys()
    )

    writer.writeheader()

    writer.writerows(raw_results)


# Save summarized window configurations.

results.sort(key=lambda row: row["Window"])

summary_file = OUTPUT / "optimization_summary.csv"

with summary_file.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )

    writer.writeheader()

    writer.writerows(results)


print()
print("All Adaptive V3 optimization experiments completed.")
print(f"Raw results: {raw_file}")
print(f"Summary: {summary_file}")
