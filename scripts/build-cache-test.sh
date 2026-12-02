#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Compiles custom cache testing program.

set -e

cd "$(dirname "$0")/.."

# Compile using SimpleScalar configuration.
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
    workloads/cache-test.c \
    cache.c \
    misc.c \
    -Wl,--gc-sections \
    -o workloads/build/cache-test \
    $(./sysprobe -libs) \
    -lm

echo "Cache testing program compiled successfully."
