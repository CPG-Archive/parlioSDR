/* AD9744, 14 Bit */
#include "dac.h"

const dac_desc_t dac = {
    .name = "ad9744",
    .bits = 14,
    .offset_binary = true,
    .latch_rising = true,
    .max_clk_hz = 40000000,   /* Grenze des Projekts (PARLIO), nicht die des Chips */
};
