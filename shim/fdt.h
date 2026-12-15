#pragma once
#include <stdint.h>

/* Read a u32/u64 (cell-size agnostic) property of /chosen. Returns 0 if absent. */
int fdt_chosen_u64(uintptr_t fdt, const char *prop, uint64_t *out);

/* Read the first (base, size) pair from /memory's reg property. Returns 0 if absent. */
int fdt_memory_range(uintptr_t fdt, uint64_t *base, uint64_t *size);
