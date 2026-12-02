#!/bin/bash

# Author: Austin Moore
# Class: CS 665
# Summarizes adaptive cache replacement results.

set -e

cd "$(dirname "$0")/.."

output="results/adaptive/adaptive_summary.csv"

echo "Workload,Policy,Seed,Accesses,Hits,Misses,Replacements,Writebacks,HitRate,MissRate,Runtime,ModelCycles,PolicySwitches" > "$output"

for file in results/adaptive/v*/*.txt
do
    awk '
        /^Workload:/        {workload=$2}
        /^Policy:/          {policy=$2}
        /^Seed:/            {seed=$2}
        /^Accesses:/        {accesses=$2}
        /^Hits:/            {hits=$2}
        /^Misses:/          {misses=$2}
        /^Replacements:/    {replacements=$2}
        /^Writebacks:/      {writebacks=$2}
        /^Hit Rate:/        {hit_rate=$3}
        /^Miss Rate:/       {miss_rate=$3}
        /^Runtime:/         {runtime=$2}
        /^Model Cycles:/    {cycles=$3}
        /^Policy Switches:/ {switches=$3}

        END {
            gsub(/%/, "", hit_rate)
            gsub(/%/, "", miss_rate)

            printf "%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s\n",
                workload, policy, seed, accesses,
                hits, misses, replacements, writebacks,
                hit_rate, miss_rate, runtime, cycles, switches
        }
    ' "$file" >> "$output"
done

echo "Adaptive summary saved to $output"
