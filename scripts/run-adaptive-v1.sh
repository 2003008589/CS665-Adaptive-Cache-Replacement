#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Runs Adaptive V1 cache workload experiments.

set -e

cd "$(dirname "$0")/.."

mkdir -p results/adaptive/v1

for workload in 1 2 3 4 5 6 7 8
do
    for seed in 1 2 3 4 5
    do
        echo "Running Adaptive V1, workload $workload, seed $seed"

        ./workloads/build/cache-workload \
            a "$workload" "$seed" \
            > "results/adaptive/v1/workload_${workload}_a_${seed}.txt"
    done
done

echo "All 40 Adaptive V1 experiments completed."
