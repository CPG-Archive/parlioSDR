# AD9744, 14 bit

Selection: `idf.py menuconfig` -> "parlioSDR DAC" -> "AD9744, 14 bit".

## Wiring (Waveshare ESP32-P4-Module-DEV-KIT)
Other boards: see the README in the respective folder below [boards/](../../boards/).

| Signal | GPIO | DAC |
|---|---|---|
| SD0 | 0 | D0 (LSB) |
| SD1 | 1 | D1 |
| SD2 | 2 | D2 |
| SD3 | 3 | D3 |
| SD4 | 4 | D4 |
| SD5 | 5 | D5 |
| SD6 | 6 | D6 |
| SD7 | 20 | D7 |
| SD8 | 48 | D8 |
| SD9 | 27 | D9 |
| SD10 | 46 | D10 |
| SD11 | 26 | D11 |
| SD12 | 25 | D12 |
| SD13 | 32 | D13 (MSB) |
| DAC_CLK | 21 | CLOCK |

GPIO39..48 are on LDO channel 4; the firmware sets it to 3.3 V.

## Notes
Offset binary; the DAC latches on the rising edge of DAC_CLK. The output circuitry is not documented here yet.

## Board design
Design files go to [hardware/](hardware/).
