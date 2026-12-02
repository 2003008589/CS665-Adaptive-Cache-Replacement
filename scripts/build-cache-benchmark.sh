#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Compiles the optimized cache benchmarking program.

set -e

cd "$(dirname "$0")/.."

make sysprobe

mkdir -p workloads/build

gcc $(./sysprobe -flags) \
    -O2 \
    -Wall \
    -I. \
    -ffunction-sections \
    -fdata-sections \
    workloads/cache-benchmark.c \
    cache.c \
    misc.c \
    -Wl,--gc-sections \
    -o workloads/build/cache-benchmark \
    $(./sysprobe -libs) \
    -lm

echo "Optimized cache benchmark compiled successfully."
