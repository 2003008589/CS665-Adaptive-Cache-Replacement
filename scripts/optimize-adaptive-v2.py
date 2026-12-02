"""
    Author: Austin Moore
    Class: CS 665
    Project: Adaptive Cache Replacement Policies

    Evaluates Adaptive V2 trial and execution
    periods across all experimental workloads.
"""

import csv
import random
import statistics
import subprocess
import time

from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

BUILD = ROOT / "scripts/build-adaptive-v2-optimization.sh"

EXECUTABLE = ROOT / "workloads/build/cache-v2-optimization"

OUTPUT = ROOT / "results/optimization/v2"

TRIALS = [250, 500, 1000, 2000]

EXECUTIONS = [3000, 7000, 10000, 20000]

WORKLOADS = range(1, 9)

SEEDS = range(1, 6)

OUTPUT.mkdir(parents=True, exist_ok=True)

results = []

configurations = []

for trial in TRIALS:

    for execution in EXECUTIONS:

        configurations.append((trial, execution))

random.Random(665).shuffle(configurations)

raw_file = OUTPUT / "optimization_raw.csv"

total_experiments = (
    len(TRIALS)
    * len(EXECUTIONS)
    * len(WORKLOADS)
    * len(SEEDS)
)

completed = 0


# Execute each parameter configuration.

with raw_file.open("w", newline="") as file:

    writer = None

    for trial, execution in configurations:

        print(
            f"Compiling trial {trial}, execution {execution}",
            flush=True
        )

        build = subprocess.run(
            [str(BUILD), str(trial), str(execution)],
            cwd=ROOT,
            capture_output=True,
            text=True
        )

        if build.returncode != 0:

            print(build.stdout)
            print(build.stderr)

            raise RuntimeError("Compilation failed.")

        # Perform an unrecorded warm-up.

        subprocess.run(
            [str(EXECUTABLE), "b", "7", "1"],
            capture_output=True,
            check=True
        )

        experiments = []

        for workload in WORKLOADS:

            for seed in SEEDS:

                experiments.append((workload, seed))

        random.Random(665).shuffle(experiments)

        for workload, seed in experiments:

            start = time.perf_counter_ns()

            result = subprocess.run(
                [
                    str(EXECUTABLE),
                    "b",
                    str(workload),
                    str(seed)
                ],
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

                    values[key.strip()] = (
                        value.strip().split()[0]
                    )

            row = {
                "Trial": trial,
                "Execution": execution,
                "Workload": values["Workload"],
                "Seed": seed,
                "Accesses": int(values["Accesses"]),
                "Hits": int(values["Hits"]),
                "Misses": int(values["Misses"]),
                "HitRate": float(
                    values["Hit Rate"].rstrip("%")
                ),
                "MissRate": float(
                    values["Miss Rate"].rstrip("%")
                ),
                "InternalRuntime": float(values["Runtime"]),
                "TotalRuntime": total_runtime,
                "ModelCycles": int(values["Model Cycles"]),
                "PolicySwitches": int(
                    values["Policy Switches"]
                )
            }

            if writer is None:

                writer = csv.DictWriter(
                    file,
                    fieldnames=row.keys()
                )

                writer.writeheader()

            writer.writerow(row)

            file.flush()

            results.append(row)

            completed += 1

            print(
                f"[{completed}/{total_experiments}] "
                f"Trial: {trial}, "
                f"Execution: {execution}, "
                f"Workload: {values['Workload']}, "
                f"Seed: {seed}, "
                f"Hit: {row['HitRate']:.4f}%, "
                f"Total: {total_runtime:.6f}s",
                flush=True
            )


# Group results by parameter configuration.

groups = {}

for result in results:

    key = (
        result["Trial"],
        result["Execution"]
    )

    if key not in groups:

        groups[key] = []

    groups[key].append(result)


summary = []

for key, group in sorted(groups.items()):

    mixed = [
        result for result in group
        if result["Workload"].startswith("mixed")
    ]

    fixed = [
        result for result in group
        if result["Workload"].startswith("fixed")
    ]

    summary.append({
        "Trial": key[0],
        "Execution": key[1],
        "Runs": len(group),

        "AverageHitRate": statistics.mean(
            result["HitRate"] for result in group
        ),

        "FixedHitRate": statistics.mean(
            result["HitRate"] for result in fixed
        ),

        "MixedHitRate": statistics.mean(
            result["HitRate"] for result in mixed
        ),

        "AverageInternalRuntime": statistics.mean(
            result["InternalRuntime"] for result in group
        ),

        "AverageTotalRuntime": statistics.mean(
            result["TotalRuntime"] for result in group
        ),

        "MixedTotalRuntime": statistics.mean(
            result["TotalRuntime"] for result in mixed
        ),

        "AverageModelCycles": statistics.mean(
            result["ModelCycles"] for result in group
        ),

        "AveragePolicySwitches": statistics.mean(
            result["PolicySwitches"] for result in group
        )
    })


# Save summarized configurations.

summary_file = OUTPUT / "optimization_summary.csv"

with summary_file.open("w", newline="") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=summary[0].keys()
    )

    writer.writeheader()

    writer.writerows(summary)


print()
print("All Adaptive V2 optimization experiments completed.")
print(f"Raw results: {raw_file}")
print(f"Summary: {summary_file}")
