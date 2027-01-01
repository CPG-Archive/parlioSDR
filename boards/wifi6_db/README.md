# Waveshare ESP32-P4-WIFI6-DB

Selection: `idf.py menuconfig` -> "parlioSDR Board". Pin assignment and board properties: [board.h](board.h).
Schematic: [ESP32-P4-WIFI6-DB.pdf](ESP32-P4-WIFI6-DB.pdf), vendor page: <https://docs.waveshare.com/ESP32-P4-WIFI6-DB>

## Network: USB only

The board has no Ethernet port and parlioSDR does not use WiFi, so the host connects over **USB-NCM on the USB 2.0
High-Speed port** (ESP 192.168.7.1, see the main [README](../../README.md)). `board.h` sets `BOARD_HAS_ETH 0`; the
firmware then leaves the Ethernet driver and its GPIOs alone.

| Connector | Use |
|---|---|
| 4-pin 1.25 mm connector "V D- D+ G" | **USB High-Speed: data connection to the host** (needs an adapter cable) |
| USB-C | power, flashing, console (CH343 bridge on UART0, GPIO37/38) |

Pin 1 of the 4-pin connector is wired **directly to the 5 V rail of the board**. If the board is also powered over
USB-C, use a cable without the 5 V wire on the High-Speed connector, otherwise two supplies are tied together.

## Pins

* Header pins 19/20 are GPIO24/25 (Full-Speed USB / USB-Serial-JTAG), not the High-Speed port. Left unused.
* GPIO7/8 (`SDA`/`SCL`) carry the I2C bus of the board with pull-ups. Left unused.
* GPIO45 (SD card supply), GPIO54 (ESP32-C5 reset), GPIO6 and GPIO14-19 (ESP32-C5), GPIO9-13 and GPIO53 (audio)
  are used on the board and are not on the header.
* The small 4-pin header next to the USB connector (`IO..`, `GND`, `RXD`, `TXD`) belongs to the **ESP32-C5**, not
  to the ESP32-P4. Do not wire the DAC there.
* The ESP32-C5 is powered and not used by parlioSDR; whatever firmware it was delivered with keeps running. Since
  WiFi causes jitter and may disturb the analog output, you can hold it in reset by driving GPIO54 low (not done by
  this firmware).

## Wiring

| Signal | GPIO | Header pin |
|---|---|---|
| SD0 | 2 | 15 |
| SD1 | 3 | 14 |
| SD2 | 4 | 12 |
| SD3 | 5 | 11 |
| SD4 | 49 | 10 |
| SD5 | 50 | 9 |
| SD6 | 28 | 7 |
| SD7 | 29 | 6 |
| SD8 | 30 | 5 |
| SD9 | 31 | 4 |
| SD10 | 51 | 2 |
| SD11 | 52 | 1 |
| SD12 | 20 | 35 |
| SD13 | 21 | 34 |
| SD14 | 22 | 32 |
| SD15 | 23 | 31 |
| DAC_CLK | 26 | 29 |

## One HAT for all PICO-format boards

The signals sit on the **same header positions** as on the [ESP32-P4-ETH](../eth/), [Pico](../pico/),
[WIFI6](../wifi6/), [WIFI6-DB](../wifi6_db/) and [Core-DEV-KIT](../core_dev_kit/); only the GPIO numbers differ.
A DAC board wired to these positions fits all five. Leave header pins 19/20 unconnected.
