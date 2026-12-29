/* dac_out.h - einziger Besitzer der PARLIO-TX-Einheit (raw und DUC) */
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
#include "esp_err.h"

typedef enum { DAC_OUT_NONE, DAC_OUT_RAW, DAC_OUT_DUC } dac_out_owner_t;

typedef struct {
    const char *src_name;      /* "PLL_F160M" oder "XTAL" */
    int         src;           /* parlio_clock_source_t   */
    double      div;
} dac_out_clk_t;

/* data_pins: 16 Eintraege SD0..SD15; clk_in_pin: -1 ohne externen Takt. Einmalig beim Start. */
esp_err_t dac_out_init(const int *data_pins, int clk_out_pin, int clk_in_pin);

/* Taktplanung; false = Rate nicht erzeugbar oder ueber dac.max_clk_hz. plan darf NULL sein. */
bool dac_out_plan_clock(uint32_t freq_hz, dac_out_clk_t *plan);
double dac_out_min_hz(void);
double dac_out_max_hz(void);

/* Einheit neu aufbauen (eine bestehende wird abgebaut, egal wem sie gehoert) und aktivieren.
 * n_pins: belegte Leitungen SD0..SD(n_pins-1), bus_width: 8 oder 16. */
esp_err_t dac_out_open(dac_out_owner_t owner, uint32_t freq_hz, int bus_width, int n_pins, size_t max_bytes);
/* Ring endlos ausgeben (Loop). */
esp_err_t dac_out_start(dac_out_owner_t owner, const void *ring, size_t bytes, uint32_t idle_value);
/* Nur wirksam, wenn die Einheit diesem Besitzer gehoert. */
void dac_out_close(dac_out_owner_t owner);
bool dac_out_is_open(dac_out_owner_t owner);
