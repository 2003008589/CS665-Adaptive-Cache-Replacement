#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Runs controlled cache replacement experiments.

set -e
set -o pipefail

cd "$(dirname "$0")/.."

mkdir -p results/baseline/controlled

echo "Running LRU test..."
./workloads/build/cache-test l | tee results/baseline/controlled/lru.txt

echo
echo "Running FIFO test..."
./workloads/build/cache-test f | tee results/baseline/controlled/fifo.txt

echo
echo "Running Random test..."
./workloads/build/cache-test r | tee results/baseline/controlled/random.txt

echo
echo "All cache replacement tests completed."
