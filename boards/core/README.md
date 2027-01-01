# Waveshare ESP32-P4-Core

Selection: `idf.py menuconfig` -> "parlioSDR Board". Pin assignment and board properties: [board.h](board.h).
Schematic: [ESP32-P4-Core.pdf](ESP32-P4-Core.pdf), vendor page: <https://docs.waveshare.com/ESP32-P4-Core>

## Network: USB only

The board has no Ethernet port and parlioSDR does not use WiFi, so the host connects over **USB-NCM on the USB 2.0
High-Speed port** (ESP 192.168.7.1, see the main [README](../../README.md)). `board.h` sets `BOARD_HAS_ETH 0`; the
firmware then leaves the Ethernet driver and its GPIOs alone.

This is a solder module (76 castellated pads), not a finished board: your carrier provides power, connectors and the
parts below. The default wiring is identical to the [Core-DEV-KIT](../core_dev_kit/), which carries this module.

## What the carrier needs for parlioSDR

| Pads | Connect |
|---|---|
| 35 `USBD_N`, 36 `USBD_P` | **USB High-Speed to the host** (data connection) |
| 49 GPIO37, 50 GPIO38 | UART0 console / flashing (TXD GPIO37, RXD GPIO38) |
| 1 `ESP_EN` | must not float (pull-up and reset button) |
| 47 GPIO35 | BOOT button to GND |
| 74 `VBAT`, 75/76 `ESP_3V3` | supply, see the ESP32-P4 datasheet |

Pads 37/38 (`USB1P1_N/P`) are GPIO24/25, the Full-Speed port; USB-NCM does not run there.

## Pins

* GPIO0/1 carry the 32.768 kHz crystal of the module. Left unused.
* GPIO39..48 are supplied by LDO VO4 inside the module; the firmware sets it to 3.3 V. Do not load `LDO_VO4`
  (pad 54) with another voltage.
* Pad numbers follow the module schematic and pin definition drawing. **The module symbol in the Core-DEV-KIT
  schematic numbers pads 39..57 differently** (GPIO26 at pad 39 instead of 56). Check your footprint before ordering
  a PCB.
* The module exists with 16 MB and 32 MB flash; both work with the project settings.

## Wiring

| Signal | GPIO | Module pad |
|---|---|---|
| SD0 | 2 | 4 |
| SD1 | 3 | 5 |
| SD2 | 4 | 6 |
| SD3 | 5 | 7 |
| SD4 | 6 | 8 |
| SD5 | 9 | 11 |
| SD6 | 10 | 12 |
| SD7 | 11 | 13 |
| SD8 | 12 | 14 |
| SD9 | 13 | 15 |
| SD10 | 53 | 71 |
| SD11 | 54 | 72 |
| SD12 | 20 | 16 |
| SD13 | 21 | 17 |
| SD14 | 22 | 18 |
| SD15 | 23 | 19 |
| DAC_CLK | 26 | 56 |
