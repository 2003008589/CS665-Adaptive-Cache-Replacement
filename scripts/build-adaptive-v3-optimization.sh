#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Compiles Adaptive V3 with a configurable evaluation window.

set -e

cd "$(dirname "$0")/.."

if [ "$#" -ne 1 ]
then
    echo "Usage: $0 <window>"
    exit 1
fi

window="$1"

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
echo "Optimization benchmark compiled successfully."
