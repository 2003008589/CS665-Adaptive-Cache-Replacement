#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Combines fixed and adaptive cache replacement results.

set -e

cd "$(dirname "$0")/.."

output="results/combined_summary.csv"

head -n 1 results/adaptive/adaptive_summary.csv > "$output"

awk 'NR > 1 {print $0 ",0"}' \
    results/baseline/workload_summary.csv >> "$output"

tail -n +2 results/adaptive/adaptive_summary.csv >> "$output"

echo "Combined summary saved to $output"
