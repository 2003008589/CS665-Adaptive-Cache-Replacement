#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Compiles Adaptive V1 with configurable parameters.

set -e

cd "$(dirname "$0")/.."

if [ "$#" -ne 2 ]
then
    echo "Usage: $0 <window> <threshold>"
    exit 1
fi

window="$1"
threshold="$2"

if ! [[ "$window" =~ ^[1-9][0-9]*$ && "$threshold" =~ ^[0-9]+$ ]]
then
    echo "Invalid parameters."
    exit 1
fi

if [ "$threshold" -gt 100 ]
then
    echo "Threshold must not exceed 100."
    exit 1
fi

make sysprobe

mkdir -p workloads/build

gcc $(./sysprobe -flags) \
    -O2 \
    -Wall \
    -I. \
    -DADAPTIVE_V1_WINDOW="$window" \
    -DADAPTIVE_V1_THRESHOLD="$threshold" \
    -ffunction-sections \
    -fdata-sections \
    workloads/cache-benchmark.c \
    cache.c \
    misc.c \
    -Wl,--gc-sections \
    -o workloads/build/cache-v1-optimization \
    $(./sysprobe -libs) \
    -lm

echo "Window: $window"
echo "Threshold: $threshold%"
echo "Optimization benchmark compiled successfully."
