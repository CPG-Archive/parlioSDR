# Vorschlag: DAC-HAL für parlioSDR

Stand: Entwurf, noch nicht implementiert (außer `main/dac_config.h` als erster Schritt).

## Ausgangslage
DAC-Wissen ist über den Code verteilt:
- Pins stehen im Board-Header (`esp32_p4_*.h`), Auflösung, Format und Flanke in `dac_config.h`.
- PARLIO wird an zwei Stellen eingerichtet: `parlio_apply()` (main.c, raw) und `out_open()` (duc.c).
- Die Ausrichtung ist fest rechtsbündig an `SD0..SD(n-1)`; der Mischer rechnet mit `bits` und `offset_binary`.

## Drei Schichten
| Schicht | weiß | weiß nicht |
|---|---|---|
| `board_*` | GPIOs, I/O-Spannung (LDO), Ethernet-PHY | welcher DAC gesteckt ist |
| `dac_*` | Auflösung, Format, Flanke, Maximaltakt, Ausrichtung, Ein/Aus | GPIO-Nummern, DSP |
| `dac_out` | PARLIO-Einheit, Ring-DMA, Taktwahl (nur noch einmal im Code) | welcher DAC, raw oder DUC |

## Schnittstelle

```c
typedef struct {
    const char *name;            /* für Log, "duc status", mDNS-TXT */
    uint8_t  bits;               /* 8..16 */
    uint8_t  lsb_pos;            /* SD-Leitung des LSB: 0 = rechtsbündig, 16-bits = linksbündig */
    bool     offset_binary;
    bool     latch_rising;
    uint32_t max_clk_hz;         /* Grenze von DAC plus Verdrahtung */
    /* optional, NULL wenn nicht nötig */
    esp_err_t (*init)(void);             /* z. B. Power-Down-Pin, Register per I2C/SPI */
    esp_err_t (*set_enable)(bool on);    /* Ausgang stumm / Power-Down */
} dac_desc_t;

extern const dac_desc_t dac;     /* genau einer, per Kconfig ausgewählt */

/* dac_out.h: einziger Besitzer der PARLIO-TX-Einheit */
esp_err_t dac_out_open(uint32_t clk_hz, int bus_width, size_t ring_bytes);
esp_err_t dac_out_start(void);
void      dac_out_close(void);
uint8_t  *dac_out_ring(void);
uint16_t  dac_silence_code(void);
```

## Ein DAC = eine Datei

```c
/* dac/dac_ad9744.c */
const dac_desc_t dac = {
    .name = "ad9744", .bits = 14, .lsb_pos = 0,
    .offset_binary = true, .latch_rising = true,
    .max_clk_hz = 40000000,      /* PARLIO-Grenze im Projekt, nicht die des Chips */
};
```

`dac/dac_r2r8.c` und `dac/dac_generic.c` (Werte aus menuconfig) entsprechend. CMake übersetzt nur die
in Kconfig gewählte Datei (`choice PARLIOSDR_DAC_TYPE`), ein neuer DAC braucht eine Datei und einen Kconfig-Eintrag.

## Regeln
1. **Kein Funktionszeiger pro Sample.** Die HAL liefert nur Parameter; der Mischer bekommt `bits`, `lsb_pos`
   und `offset_binary` einmal in `sdr_dsp_cfg_t`. `lsb_pos` wird dort in den vorhandenen Shift und Offset eingerechnet.
2. **Auswahl zur Compile-Zeit.** Der DAC ist fest verdrahtet; Umschalten zur Laufzeit bringt nur Fehlerquellen.
3. **raw bleibt Durchreichen.** Keine Konvertierung im ESP; der PC muss das Format des DAC liefern.
   Name, Bits und Format per mDNS bzw. Steuerport melden, damit der Player sie übernehmen kann.
4. **`max_clk_hz` begrenzt beide Modi** (`rate` und `duc maxrate`).

## Was nicht in diese HAL passt
- **Zweikanalige DACs** (I und Q gemultiplext): brauchen ein anderes Ausgabeformat und im DUC einen Pfad ohne Mischer.
  Dafür später ein Feld `channels` bzw. eine eigene Ausgabestufe vorsehen.
- **Serielle DACs** (I2S, SPI): andere Peripherie, also eine zweite Implementierung von `dac_out`.

## Umsetzung in Schritten (jeder für sich testbar)
1. `dac_out.c` herausziehen und von raw und DUC benutzen lassen. Verhalten unverändert.
2. `dac_desc_t` einführen, Werte aus `dac_config.h` übernehmen.
3. `lsb_pos` im Mischer plus Host-Test für alle Kombinationen aus Bits, Ausrichtung und Format.
4. Board-Header auf eine `board_t`-Struktur umstellen, Auswahl per Kconfig statt `#include` in main.c.
