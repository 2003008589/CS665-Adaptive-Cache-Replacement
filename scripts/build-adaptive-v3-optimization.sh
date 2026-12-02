#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Compiles Adaptive V3 with a configurable evaluation window.

set -e

cd "$(dirname "$0")/.."

if [ "$#" -lt 1 ] || [ "$#" -gt 2 ]
then
    echo "Usage: $0 <window> [optimized]"
    exit 1
fi

window="$1"
optimized="${2:-0}"

if [[ "$optimized" != "0" && "$optimized" != "1" ]]
then
    echo "Optimization must be 0 or 1."
    exit 1
fi

if ! [[ "$window" =~ ^[1-9][0-9]*$ ]]
then
    echo "Invalid evaluation window."
    exit 1
fi

make sysprobe

mkdir -p workloads/build

gcc $(./sysprobe -flags) \
    -O2 \
    -Wall \
    -I. \
    -DADAPTIVE_V3_OPTIMIZED="$optimized" \
    -DADAPTIVE_V3_WINDOW="$window" \
    -ffunction-sections \
    -fdata-sections \
    workloads/cache-benchmark.c \
    cache.c \
    misc.c \
    -Wl,--gc-sections \
    -o workloads/build/cache-v3-optimization \
    $(./sysprobe -libs) \
    -lm

echo "Window: $window"
echo "Optimized: $optimized"
echo "Optimization benchmark compiled successfully."
