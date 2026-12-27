/* dac_config.h - Eigenschaften des angeschlossenen DAC (idf.py menuconfig -> "parlioSDR DAC") */
#pragma once
#include "sdkconfig.h"

#define PARLIOSDR_DAC_BITS CONFIG_PARLIOSDR_DAC_BITS

#ifdef CONFIG_PARLIOSDR_DAC_OFFSET_BINARY
#define PARLIOSDR_DAC_OFFSET_BINARY 1
#else
#define PARLIOSDR_DAC_OFFSET_BINARY 0
#endif

/* PARLIO_SAMPLE_EDGE_POS: Daten wechseln an der fallenden Flanke, der DAC uebernimmt an der steigenden. */
#ifdef CONFIG_PARLIOSDR_DAC_LATCH_RISING
#define PARLIOSDR_DAC_SAMPLE_EDGE PARLIO_SAMPLE_EDGE_POS
#else
#define PARLIOSDR_DAC_SAMPLE_EDGE PARLIO_SAMPLE_EDGE_NEG
#endif
