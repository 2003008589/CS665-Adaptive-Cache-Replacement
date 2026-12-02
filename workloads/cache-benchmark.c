/*
    Author: Austin Moore
    Class: CS 665
    Project: Adaptive Cache Replacement Policies

    Generates controlled fixed and mixed cache access workloads
    for evaluating cache replacement policy performance.
*/

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "cache.h"

#define BLOCK_SIZE 32
#define NUM_SETS 128
#define ASSOCIATIVITY 4
#define TOTAL_ACCESSES 10000000
#define WORKLOAD_LENGTH 100000
#define WINDOW_SIZE 10000

/* Simulates access to the next level of memory */
static unsigned int memory_access(enum mem_cmd cmd,
                                  md_addr_t addr,
                                  int bsize,
                                  struct cache_blk_t *blk,
                                  tick_t now)
{
    return 100;
}

/* Determines current workload behavior */
static int get_pattern(int workload, int access)
{
    int phase = access / WINDOW_SIZE;

    switch(workload)
    {
        case 1:
            return 1;

        case 2:
            return 2;

        case 3:
            return 3;

        case 4:
            if(phase % 2 == 0)
            {
                return 1;
            }

            return 2;

        case 5:
            if(phase % 2 == 0)
            {
                return 2;
            }

            return 3;

        case 6:
            if(phase % 2 == 0)
            {
                return 3;
            }

            return 1;

        case 7:
            return (phase % 3) + 1;

        case 8:
            if(access < 7000)
            {
                return 1;
            }

            else if(access < 20000)
            {
                return 3;
            }

            else if(access < 25000)
            {
                return 2;
            }

            else if(access < 50000)
            {
                return 1;
            }

            else if(access < 60000)
            {
                return 2;
            }

            return 3;

        default:
            return 1;
    }
}

/* Generates an address matching current workload behavior */
static md_addr_t get_address(int pattern, int access)
{
    int set = access % NUM_SETS;
    int index = access / NUM_SETS;
    int tag;

    int fifo_pattern[] = {3, 2, 5, 1, 2, 0,
                          4, 5, 3, 1, 0, 4};

    /* LRU-favored access pattern */
    if(pattern == 1)
    {
        if(index % 4 == 3)
        {
            tag = 100 + index;
        }

        else
        {
            tag = index % 4;
        }
    }

    /* FIFO-favored access pattern */
    else if(pattern == 2)
    {
        tag = fifo_pattern[index % 12];
    }

    /* Random-favored access pattern */
    else
    {
        tag = index % 5;
    }

    return (((md_addr_t)tag + 1) * NUM_SETS + set) * BLOCK_SIZE;
}

int main(int argc, char **argv)
{
    struct cache_t *cache;
    enum cache_policy policy;

    int workload;
    int seed;
    int pattern;
    int i;

    md_addr_t address;
    tick_t now = 0;

    double hit_rate;
    double miss_rate;
    double runtime;

    struct timespec start;
    struct timespec end;

    char *workload_names[] =
    {
        "fixed-lru",
        "fixed-fifo",
        "fixed-random",
        "mixed-lru-fifo",
        "mixed-fifo-random",
        "mixed-random-lru",
        "mixed-all",
        "mixed-irregular"
    };

    /* Validate arguments */
    if(argc != 4 || strlen(argv[1]) != 1)
    {
        printf("Usage: %s <policy> <workload> <seed>\n", argv[0]);
        return 1;
    }

    workload = atoi(argv[2]);
    seed = atoi(argv[3]);

    if(workload < 1 || workload > 8 || seed < 1)
    {
        printf("Invalid workload or seed.\n");
        return 1;
    }

    /* Initialize cache */
    policy = cache_char2policy(argv[1][0]);
    mysrand(seed);

    cache = cache_create("dl1",
                         NUM_SETS,
                         BLOCK_SIZE,
                         0,
                         0,
                         ASSOCIATIVITY,
                         policy,
                         memory_access,
                         1);

    clock_gettime(CLOCK_MONOTONIC, &start);

    /* Execute workload */
    for(i = 0; i < TOTAL_ACCESSES; i++)
    {
        pattern = get_pattern(workload, i % WORKLOAD_LENGTH);
        address = get_address(pattern, i % WORKLOAD_LENGTH);

        now += cache_access(cache,
                            Read,
                            address,
                            NULL,
                            4,
                            now,
                            NULL,
                            NULL);
    }

    clock_gettime(CLOCK_MONOTONIC, &end);

    /* Calculate final statistics */
    runtime = (double)(end.tv_sec - start.tv_sec);

    runtime += (double)(end.tv_nsec - start.tv_nsec)
               / 1000000000.0;

    hit_rate = (double)cache->hits / TOTAL_ACCESSES;
    miss_rate = (double)cache->misses / TOTAL_ACCESSES;

    printf("Workload:     %s\n", workload_names[workload - 1]);
    printf("Policy:       %c\n", argv[1][0]);
    printf("Seed:         %d\n", seed);
    printf("Capacity:     %d bytes\n",
           NUM_SETS * BLOCK_SIZE * ASSOCIATIVITY);

    printf("Accesses:     %d\n", TOTAL_ACCESSES);
    printf("Hits:         %lld\n", (long long)cache->hits);
    printf("Misses:       %lld\n", (long long)cache->misses);
    printf("Replacements: %lld\n", (long long)cache->replacements);
    printf("Writebacks:   %lld\n", (long long)cache->writebacks);
    printf("Hit Rate:     %.4f%%\n", hit_rate * 100);
    printf("Miss Rate:    %.4f%%\n", miss_rate * 100);
    printf("Runtime:      %.9f seconds\n", runtime);
    printf("Model Cycles: %lld\n", (long long)now);
    printf("Policy Switches: %lld\n", (long long)cache->policy_switches);

    return 0;
}
