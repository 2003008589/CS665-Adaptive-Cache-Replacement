#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Compiles experimental cache workload program.

set -e

cd "$(dirname "$0")/.."

make sysprobe

mkdir -p workloads/build

gcc $(./sysprobe -flags) \
    -DDEBUG \
    -O0 \
    -g \
    -Wall \
    -I. \
    -ffunction-sections \
    -fdata-sections \
    workloads/cache-workload.c \
    cache.c \
    misc.c \
    -Wl,--gc-sections \
    -o workloads/build/cache-workload \
    $(./sysprobe -libs) \
    -lm

echo "Cache workload program compiled successfully."
