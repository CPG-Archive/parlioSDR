/* R2R-Leiter, 10 Bit */
#include "dac.h"

const dac_desc_t dac = {
    .name = "r2r10",
    .bits = 10,
    .offset_binary = true,
    .latch_rising = true,
    .max_clk_hz = 40000000,   /* Grenze des Projekts (PARLIO), analog nicht vermessen */
};
