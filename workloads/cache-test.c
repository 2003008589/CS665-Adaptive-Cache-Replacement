/*
    Author: Austin Moore
    Class: CS 665
    Project: Adaptive Cache Replacement Policies

    Tests cache replacement policies using controlled memory
    access sequences and SimpleScalar's cache implementation.
*/

#include <stdio.h>
#include <stdlib.h>
#include "cache.h"

#define BLOCK_SIZE 32
#define NUM_SETS 1
#define ASSOCIATIVITY 4

/* Simulates access to the next level of memory */
static unsigned int memory_access(enum mem_cmd cmd,
                                  md_addr_t addr,
                                  int bsize,
                                  struct cache_blk_t *blk,
                                  tick_t now)
{
    return 100;
}

int main(int argc, char **argv)
{
    struct cache_t *cache;
    enum cache_policy policy;

    int workload[] = {1, 2, 3, 4, 1, 5, 1};
    int accesses = sizeof(workload) / sizeof(workload[0]);

    tick_t now = 0;
    counter_t previous_hits;
    md_addr_t address;

    double hit_rate;
    double miss_rate;

    int i;

    /* Validate command line arguments */
    if(argc != 2 || argv[1][0] == '\0' || argv[1][1] != '\0')
    {
        printf("Usage: %s <policy>\n", argv[0]);
        printf("Policies: l = LRU, f = FIFO, r = Random\n");

        return 1;
    }

    /* Select replacement policy */
    policy = cache_char2policy(argv[1][0]);

    /* Initialize random number generator */
    mysrand(1);

    /* Initialize cache */
    cache = cache_create("dl1",
                         NUM_SETS,
                         BLOCK_SIZE,
                         0,
                         0,
                         ASSOCIATIVITY,
                         policy,
                         memory_access,
                         1);

    printf("Cache Replacement Policy: %c\n", argv[1][0]);
    printf("Cache Capacity: %d bytes\n\n",
           NUM_SETS * BLOCK_SIZE * ASSOCIATIVITY);

    /* Execute controlled memory accesses */
    for(i = 0; i < accesses; i++)
    {
        address = (md_addr_t)workload[i] * BLOCK_SIZE;
        previous_hits = cache->hits;

        now += cache_access(cache,
                            Read,
                            address,
                            NULL,
                            4,
                            now,
                            NULL,
                            NULL);

        printf("Access %d: Block %d - ", i + 1, workload[i]);

        if(cache->hits > previous_hits)
        {
            printf("HIT\n");
        }

        else
        {
            printf("MISS\n");
        }
    }

    /* Calculate final cache statistics */
    hit_rate = (double)cache->hits / accesses;
    miss_rate = (double)cache->misses / accesses;

    printf("\nCache Statistics\n");
    printf("-------------------------\n");
    printf("Accesses:     %d\n", accesses);
    printf("Hits:         %lld\n", (long long)cache->hits);
    printf("Misses:       %lld\n", (long long)cache->misses);
    printf("Replacements: %lld\n", (long long)cache->replacements);
    printf("Writebacks:   %lld\n", (long long)cache->writebacks);
    printf("Hit Rate:     %.4f%%\n", hit_rate * 100);
    printf("Miss Rate:    %.4f%%\n", miss_rate * 100);

    return 0;
}
