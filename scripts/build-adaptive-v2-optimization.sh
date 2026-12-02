#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Compiles Adaptive V2 with configurable parameters.

set -e

cd "$(dirname "$0")/.."

if [ "$#" -ne 2 ]
then
    echo "Usage: $0 <trial> <execution>"
    exit 1
fi

trial="$1"
execution="$2"

if ! [[ "$trial" =~ ^[1-9][0-9]*$ && "$execution" =~ ^[1-9][0-9]*$ ]]
then
    echo "Invalid parameters."
    exit 1
fi

make sysprobe

mkdir -p workloads/build

gcc $(./sysprobe -flags) \
    -O2 \
    -Wall \
    -I. \
    -DADAPTIVE_V2_TRIAL="$trial" \
    -DADAPTIVE_V2_EXECUTION="$execution" \
    -ffunction-sections \
    -fdata-sections \
    workloads/cache-benchmark.c \
    cache.c \
    misc.c \
    -Wl,--gc-sections \
    -o workloads/build/cache-v2-optimization \
    $(./sysprobe -libs) \
    -lm

echo "Trial Period: $trial"
echo "Execution Period: $execution"
echo "Optimization benchmark compiled successfully."
