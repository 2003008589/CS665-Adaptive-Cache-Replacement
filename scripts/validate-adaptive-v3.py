"""
    Author: Austin Moore
    Class: CS 665
    Project: Adaptive Cache Replacement Policies

    Validates Adaptive V3 parameter and computational
    optimizations using randomized repeated experiments.
"""

import csv
import random
import statistics
import subprocess
import time

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

OUTPUT = ROOT / "results/optimization/v3/validation"

WINDOWS = [1000, 2000, 10000]

OPTIMIZATIONS = [0, 1]

WORKLOADS = range(1, 9)

SEEDS = range(1, 6)

REPETITIONS = 10

OUTPUT.mkdir(parents=True, exist_ok=True)

experiments = []

results = []

reference = {}


# Generate experimental configurations.

for window in WINDOWS:

    for optimized in OPTIMIZATIONS:

        for workload in WORKLOADS:

            for seed in SEEDS:

                for repetition in range(1, REPETITIONS + 1):

                    experiments.append(
                        (
                            window,
                            optimized,
                            workload,
                            seed,
                            repetition
                        )
                    )


random.Random(665).shuffle(experiments)


# Warm up each executable.

for window in WINDOWS:

    for optimized in OPTIMIZATIONS:

        executable = (
            ROOT / "workloads/build"
            / f"cache-v3-{window}-{optimized}"
        )

        subprocess.run(
            [str(executable), "c", "7", "1"],
            capture_output=True,
            check=True
        )


# Run randomized experiments.

raw_file = OUTPUT / "validation_raw.csv"

with raw_file.open("w", newline="") as file:

    writer = None

    for index, experiment in enumerate(experiments, 1):

        window, optimized, workload, seed, repetition = experiment

        executable = (
            ROOT / "workloads/build"
            / f"cache-v3-{window}-{optimized}"
        )

        start = time.perf_counter_ns()

        result = subprocess.run(
            [
                str(executable),
                "c",
                str(workload),
                str(seed)
            ],
            capture_output=True,
            text=True,
            check=True
        )

        end = time.perf_counter_ns()

        runtime = (end - start) / 1000000000.0

        values = {}

        for line in result.stdout.splitlines():

            if ":" in line:

                key, value = line.split(":", 1)

                values[key.strip()] = value.strip().split()[0]

        row = {
            "Window": window,
            "Optimized": optimized,
            "Workload": values["Workload"],
            "Seed": seed,
            "Repetition": repetition,
            "Accesses": int(values["Accesses"]),
            "Hits": int(values["Hits"]),
            "Misses": int(values["Misses"]),
            "Replacements": int(values["Replacements"]),
            "Writebacks": int(values["Writebacks"]),
            "HitRate": float(values["Hit Rate"].rstrip("%")),
            "MissRate": float(values["Miss Rate"].rstrip("%")),
            "InternalRuntime": float(values["Runtime"]),
            "TotalRuntime": runtime,
            "ModelCycles": int(values["Model Cycles"]),
            "PolicySwitches": int(values["Policy Switches"])
        }

        if row["Accesses"] != 10000000:

            raise RuntimeError("Incorrect access count.")

        if row["Hits"] + row["Misses"] != row["Accesses"]:

            raise RuntimeError("Incorrect hit and miss counts.")

        # Verify deterministic behavior across both implementations.

        key = (window, workload, seed)

        signature = (
            row["Accesses"],
            row["Hits"],
            row["Misses"],
            row["Replacements"],
            row["Writebacks"],
            row["ModelCycles"],
            row["PolicySwitches"]
        )

        if key not in reference:

            reference[key] = signature

        elif reference[key] != signature:

            raise RuntimeError(
                f"Regression detected: {key}"
            )

        if writer is None:

            writer = csv.DictWriter(
                file,
                fieldnames=row.keys()
            )

            writer.writeheader()

        writer.writerow(row)

        file.flush()

        results.append(row)

        print(
            f"[{index}/{len(experiments)}] "
            f"Window: {window}, "
            f"Optimized: {optimized}, "
            f"Workload: {row['Workload']}, "
            f"Seed: {seed}, "
            f"Total: {runtime * 1000:.3f} ms",
            flush=True
        )


# Group results by window and optimization.

groups = {}

for row in results:

    key = (row["Window"], row["Optimized"])

    if key not in groups:

        groups[key] = []

    groups[key].append(row)


summary = []

for key, group in sorted(groups.items()):

    mixed = [
        row for row in group
        if row["Workload"].startswith("mixed")
    ]

    fixed = [
        row for row in group
        if row["Workload"].startswith("fixed")
    ]

    runtime = [
        row["TotalRuntime"] for row in group
    ]

    summary.append({
        "Window": key[0],
        "Optimized": key[1],
        "Runs": len(group),

        "AverageHitRate": statistics.mean(
            row["HitRate"] for row in group
        ),

        "FixedHitRate": statistics.mean(
            row["HitRate"] for row in fixed
        ),

        "MixedHitRate": statistics.mean(
            row["HitRate"] for row in mixed
        ),

        "AverageInternalRuntime": statistics.mean(
            row["InternalRuntime"] for row in group
        ),

        "AverageTotalRuntime": statistics.mean(runtime),

        "MedianTotalRuntime": statistics.median(runtime),

        "TotalRuntimeStdDev": statistics.stdev(runtime),

        "MixedTotalRuntime": statistics.mean(
            row["TotalRuntime"] for row in mixed
        ),

        "AverageModelCycles": statistics.mean(
            row["ModelCycles"] for row in group
        ),

        "AveragePolicySwitches": statistics.mean(
            row["PolicySwitches"] for row in group
        )
    })


# Save summarized results.

summary_file = OUTPUT / "validation_summary.csv"

with summary_file.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=summary[0].keys()
    )

    writer.writeheader()

    writer.writerows(summary)


print()
print("All Adaptive V3 validation experiments completed.")
print("All deterministic statistics matched.")
print(f"Raw results: {raw_file}")
print(f"Summary: {summary_file}")
