# R2R ladder, 10 bit

Selection: `idf.py menuconfig` -> "parlioSDR DAC" -> "R2R ladder, 10 bit".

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
| SD9 | 27 | D9 (MSB) |
| DAC_CLK | 21 | not connected |

GPIO39..48 are on LDO channel 4; the firmware sets it to 3.3 V.

## Circuit principle
A resistor 2R goes from each data bit to the ladder, with R between the nodes. At the LSB end another resistor 2R
terminates the ladder to GND; the output is the node at the MSB. Output impedance: R.
Unloaded, the output ranges from 0 V to about 3.3 V x 1023/1024.
The clock DAC_CLK is not needed (no latch).

Resistor values, tolerance and output filter are still to be defined.

Raw mode: send `width 16`, with the 10-bit data right-aligned.

## Board design
Design files go to [hardware/](hardware/).
