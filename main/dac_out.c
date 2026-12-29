#include "dac_out.h"
#include "dac.h"
#include "esp_log.h"
#include "driver/parlio_tx.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"

#define TAG "DACOUT"

#define PLL_HZ     160000000u
#define XTAL_HZ     40000000u
#define MAX_DIV     255.0          /* Hardware-Grenze 256, ein Schritt Reserve */
#define PARLIO_MAX_HZ 40000000u    /* maximaler IO-Takt */

static parlio_tx_unit_handle_t s_unit;
static dac_out_owner_t s_owner = DAC_OUT_NONE;
static SemaphoreHandle_t s_lock;
static int s_pins[16], s_clk_out, s_clk_in;

esp_err_t dac_out_init(const int *data_pins, int clk_out_pin, int clk_in_pin)
{
    for (int i = 0; i < 16; i++) s_pins[i] = data_pins[i];
    s_clk_out = clk_out_pin;
    s_clk_in = clk_in_pin;
    s_lock = xSemaphoreCreateMutex();
    return s_lock ? ESP_OK : ESP_ERR_NO_MEM;
}

double dac_out_max_hz(void) { return dac.max_clk_hz < PARLIO_MAX_HZ ? dac.max_clk_hz : PARLIO_MAX_HZ; }
double dac_out_min_hz(void) { return (double)XTAL_HZ / MAX_DIV; }

/* PLL_F160M, solange der Teiler <= MAX_DIV ist, sonst XTAL (40 MHz, Raten ab ca. 0,157 MSPS). */
bool dac_out_plan_clock(uint32_t freq_hz, dac_out_clk_t *plan)
{
    if (freq_hz == 0 || freq_hz > (uint32_t)dac_out_max_hz()) return false;
    const double dp = (double)PLL_HZ / freq_hz, dx = (double)XTAL_HZ / freq_hz;
    dac_out_clk_t p;
    if (dp >= 1.0 && dp <= MAX_DIV)      p = (dac_out_clk_t){ "PLL_F160M", PARLIO_CLK_SRC_PLL_F160M, dp };
    else if (dx >= 1.0 && dx <= MAX_DIV) p = (dac_out_clk_t){ "XTAL", PARLIO_CLK_SRC_XTAL, dx };
    else return false;
    if (plan) *plan = p;
    return true;
}

/* Nur mit s_lock */
static void destroy(void)
{
    if (s_unit) {
        parlio_tx_unit_disable(s_unit);
        parlio_del_tx_unit(s_unit);
        s_unit = NULL;
    }
    s_owner = DAC_OUT_NONE;
}

esp_err_t dac_out_open(dac_out_owner_t owner, uint32_t freq_hz, int bus_width, int n_pins, size_t max_bytes)
{
    dac_out_clk_t clk;
    if (!dac_out_plan_clock(freq_hz, &clk)) return ESP_ERR_INVALID_ARG;   /* laufende Ausgabe bleibt */

    xSemaphoreTake(s_lock, portMAX_DELAY);
    destroy();
    parlio_tx_unit_config_t cfg = {
        .clk_src = (parlio_clock_source_t)clk.src,
        .data_width = (uint32_t)bus_width,
        .clk_out_gpio_num = s_clk_out,
        .clk_in_gpio_num = s_clk_in,
        .valid_gpio_num = -1,
        .output_clk_freq_hz = freq_hz,
        /* POS: Daten wechseln an der fallenden Flanke, der DAC uebernimmt an der steigenden. */
        .sample_edge = dac.latch_rising ? PARLIO_SAMPLE_EDGE_POS : PARLIO_SAMPLE_EDGE_NEG,
        .trans_queue_depth = 2,
        .max_transfer_size = max_bytes,
    };
    for (int i = 0; i < 16; i++) cfg.data_gpio_nums[i] = (i < n_pins) ? s_pins[i] : -1;

    esp_err_t e = parlio_new_tx_unit(&cfg, &s_unit);
    if (e != ESP_OK) s_unit = NULL;
    else if ((e = parlio_tx_unit_enable(s_unit)) != ESP_OK) { parlio_del_tx_unit(s_unit); s_unit = NULL; }
    if (e == ESP_OK) {
        s_owner = owner;
        ESP_LOGI(TAG, "%s (%s): %d Leitungen, %d-Bit-Bus, %.3f MSPS (Takt: %s, Teiler %.2f)",
                 owner == DAC_OUT_RAW ? "raw" : "DUC", dac.name, n_pins, bus_width, freq_hz / 1e6, clk.src_name, clk.div);
    } else {
        ESP_LOGE(TAG, "PARLIO: %s", esp_err_to_name(e));
    }
    xSemaphoreGive(s_lock);
    return e;
}

esp_err_t dac_out_start(dac_out_owner_t owner, const void *ring, size_t bytes, uint32_t idle_value)
{
    esp_err_t e = ESP_ERR_INVALID_STATE;
    xSemaphoreTake(s_lock, portMAX_DELAY);
    if (s_unit && s_owner == owner) {
        parlio_transmit_config_t tc = { .idle_value = idle_value };
        tc.flags.loop_transmission = 1;
        e = parlio_tx_unit_transmit(s_unit, ring, bytes * 8, &tc);   /* Laenge in Bits */
    }
    xSemaphoreGive(s_lock);
    return e;
}

void dac_out_close(dac_out_owner_t owner)
{
    xSemaphoreTake(s_lock, portMAX_DELAY);
    if (s_owner == owner) destroy();
    xSemaphoreGive(s_lock);
}

bool dac_out_is_open(dac_out_owner_t owner)
{
    xSemaphoreTake(s_lock, portMAX_DELAY);
    const bool r = s_unit && s_owner == owner;
    xSemaphoreGive(s_lock);
    return r;
}
