/* dac.h - Beschreibung des fest verdrahteten DAC. Genau ein Ordner unter dac/ liefert "dac",
 * ausgewaehlt per menuconfig -> "parlioSDR DAC". Alle DACs haengen rechtsbuendig an SD0..SD(bits-1). */
#pragma once
#include <stdint.h>
#include <stdbool.h>

typedef struct {
    const char *name;          /* Log, "duc status", mDNS-TXT "dac="                          */
    uint8_t     bits;          /* 8, 10, 12, 14 oder 16                                       */
    bool        offset_binary; /* false = Zweierkomplement                                    */
    bool        latch_rising;  /* DAC uebernimmt an der steigenden Flanke (R2R: ohne Bedeutung) */
    uint32_t    max_clk_hz;    /* Grenze von DAC plus Verdrahtung, gilt fuer raw und DUC      */
} dac_desc_t;

extern const dac_desc_t dac;
