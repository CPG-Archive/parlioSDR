/* Anderer paralleler DAC: Werte aus menuconfig -> "parlioSDR DAC" */
#include "sdkconfig.h"
#include "dac.h"

const dac_desc_t dac = {
    .name = "generic",
    .bits = CONFIG_PARLIOSDR_DAC_BITS,
#ifdef CONFIG_PARLIOSDR_DAC_OFFSET_BINARY
    .offset_binary = true,
#endif
#ifdef CONFIG_PARLIOSDR_DAC_LATCH_RISING
    .latch_rising = true,
#endif
    .max_clk_hz = 40000000,
};
