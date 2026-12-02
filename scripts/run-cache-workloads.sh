#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Runs fixed and mixed cache workload experiments.

set -e
set -o pipefail

cd "$(dirname "$0")/.."

mkdir -p results/baseline/workloads

for workload in 1 2 3 4 5 6 7 8
do
    for policy in l f r
    do
        for seed in 1 2 3 4 5
        do
            echo "Running workload $workload, policy $policy, seed $seed"

            ./workloads/build/cache-workload \
                "$policy" "$workload" "$seed" \
                > "results/baseline/workloads/workload_${workload}_${policy}_${seed}.txt"
        done
    done
done

echo "All 120 baseline experiments completed."
