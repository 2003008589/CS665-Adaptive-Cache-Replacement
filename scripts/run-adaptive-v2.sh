#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Runs Adaptive V2 cache workload experiments.

set -e

cd "$(dirname "$0")/.."

mkdir -p results/adaptive/v2

for workload in 1 2 3 4 5 6 7 8
do
    for seed in 1 2 3 4 5
    do
        echo "Running Adaptive V2, workload $workload, seed $seed"

        ./workloads/build/cache-workload \
            b "$workload" "$seed" \
            > "results/adaptive/v2/workload_${workload}_b_${seed}.txt"
    done
done

echo "All 40 Adaptive V2 experiments completed."
