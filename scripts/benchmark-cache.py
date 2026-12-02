"""
    Author: Austin Moore
    Class: CS 665
    Project: Adaptive Cache Replacement Policies

    Measures cache effectiveness and total execution time
    across all six cache replacement policies.
"""

import csv
import random
import statistics
import subprocess
import time
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

EXECUTABLE = ROOT / "workloads/build/cache-benchmark"

POLICIES = ["l", "f", "r", "a", "b", "c"]

WORKLOADS = range(1, 9)

SEEDS = range(1, 6)

REPETITIONS = 10

if len(sys.argv) >= 2:
    REPETITIONS = int(sys.argv[1])

if REPETITIONS < 1:
    raise ValueError("Repetitions must be positive.")

OUTPUT = ROOT / "results/performance" / f"repetitions_{REPETITIONS}"

if len(sys.argv) >= 3:

    EXECUTABLE = Path(sys.argv[2]).resolve()

    if len(sys.argv) >= 5:

        POLICIES = [sys.argv[4]]

    else:

        POLICIES = ["a"]

if len(sys.argv) >= 4:

    OUTPUT = Path(sys.argv[3]).resolve()


OUTPUT.mkdir(parents=True, exist_ok=True)


def run_benchmark(workload, policy, seed):

    start = time.perf_counter_ns()

    result = subprocess.run(
        [str(EXECUTABLE), policy, str(workload), str(seed)],
        capture_output=True,
        text=True,
        check=True
    )

    end = time.perf_counter_ns()

    total_runtime = (end - start) / 1000000000.0

    values = {}

    for line in result.stdout.splitlines():

        if ":" in line:

            key, value = line.split(":", 1)

            values[key.strip()] = value.strip().split()[0]

    return {
        "Workload": values["Workload"],
        "Policy": policy,
        "Seed": seed,
        "Accesses": int(values["Accesses"]),
        "Hits": int(values["Hits"]),
        "Misses": int(values["Misses"]),
        "HitRate": float(values["Hit Rate"].rstrip("%")),
        "MissRate": float(values["Miss Rate"].rstrip("%")),
        "InternalRuntime": float(values["Runtime"]),
        "TotalRuntime": total_runtime,
        "ModelCycles": int(values["Model Cycles"]),
        "PolicySwitches": int(values["Policy Switches"])
    }


# Perform an unrecorded warm-up for each policy.

for policy in POLICIES:

    run_benchmark(7, policy, 1)


# Generate and randomize all experimental configurations.

experiments = []

for workload in WORKLOADS:

    for policy in POLICIES:

        for seed in SEEDS:

            for repetition in range(1, REPETITIONS + 1):

                experiments.append(
                    (workload, policy, seed, repetition)
                )


random.Random(665).shuffle(experiments)

results = []

raw_file = OUTPUT / "benchmark_raw.csv"

with raw_file.open("w", newline="") as file:

    writer = None

    for index, experiment in enumerate(experiments, 1):

        workload, policy, seed, repetition = experiment

        result = run_benchmark(workload, policy, seed)

        result["Repetition"] = repetition

        if writer is None:

            writer = csv.DictWriter(
                file,
                fieldnames=result.keys()
            )

            writer.writeheader()

        writer.writerow(result)

        file.flush()

        results.append(result)

        print(
            f"[{index}/{len(experiments)}] "
            f"{result['Workload']}, "
            f"Policy: {policy}, "
            f"Seed: {seed}, "
            f"Repetition: {repetition}, "
            f"Total: {result['TotalRuntime']:.6f}s",
            flush=True
        )


# Group experimental results by workload and policy.

groups = {}

for result in results:

    key = (result["Workload"], result["Policy"])

    if key not in groups:

        groups[key] = []

    groups[key].append(result)


summary = []

for key, group in sorted(groups.items()):

    internal = [
        result["InternalRuntime"] for result in group
    ]

    total = [
        result["TotalRuntime"] for result in group
    ]

    summary.append({
        "Workload": key[0],
        "Policy": key[1],
        "Runs": len(group),
        "Accesses": group[0]["Accesses"],
        "AverageHitRate": statistics.mean(
            result["HitRate"] for result in group
        ),
        "AverageMissRate": statistics.mean(
            result["MissRate"] for result in group
        ),
        "AverageInternalRuntime": statistics.mean(internal),
        "MedianInternalRuntime": statistics.median(internal),
        "InternalRuntimeStdDev": statistics.stdev(internal),
        "AverageTotalRuntime": statistics.mean(total),
        "MedianTotalRuntime": statistics.median(total),
        "TotalRuntimeStdDev": statistics.stdev(total),
        "MinimumTotalRuntime": min(total),
        "MaximumTotalRuntime": max(total),
        "AverageModelCycles": statistics.mean(
            result["ModelCycles"] for result in group
        ),
        "AveragePolicySwitches": statistics.mean(
            result["PolicySwitches"] for result in group
        )
    })


summary_file = OUTPUT / "benchmark_summary.csv"

with summary_file.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=summary[0].keys()
    )

    writer.writeheader()

    writer.writerows(summary)


print()
print("All benchmark experiments completed.")
print(f"Raw results: {raw_file}")
print(f"Summary: {summary_file}")
