#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Runs Adaptive V3 cache workload experiments.

set -e

cd "$(dirname "$0")/.."

mkdir -p results/adaptive/v3

for workload in 1 2 3 4 5 6 7 8
do
    for seed in 1 2 3 4 5
    do
        echo "Running Adaptive V3, workload $workload, seed $seed"

        ./workloads/build/cache-workload \
            c "$workload" "$seed" \
            > "results/adaptive/v3/workload_${workload}_c_${seed}.txt"
    done
done

echo "All 40 Adaptive V3 experiments completed."
