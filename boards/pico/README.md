# Waveshare ESP32-P4-Pico

Selection: `idf.py menuconfig` -> "parlioSDR Board". Pin assignment and board properties: [board.h](board.h).
Schematic: [ESP32-P4-Pico.pdf](ESP32-P4-Pico.pdf), vendor page: <https://docs.waveshare.com/ESP32-P4-Pico>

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

* Same GPIO assignment and header positions as the [ESP32-P4-ETH](../eth/).
* Header pins 19/20 are GPIO24/25 (Full-Speed USB / USB-Serial-JTAG), not the High-Speed port. Left unused.
* GPIO7/8 (`SDA`/`SCL`) carry the I2C bus of the board with pull-ups. Left unused.
* GPIO45 (SD card supply), GPIO9-13 and GPIO53 (audio) are used on the board and are not on the header.

## Chip revision

The Waveshare page names the ESP32-P4NRW32X, the schematic ESP32-P4NRW32. The build settings of this project expect
revision v3.x. Check the revision printed by `idf.py flash` if the firmware does not start.

## Wiring

| Signal | GPIO | Header pin |
|---|---|---|
| SD0 | 2 | 15 |
| SD1 | 3 | 14 |
| SD2 | 4 | 12 |
| SD3 | 5 | 11 |
| SD4 | 6 | 10 |
| SD5 | 14 | 9 |
| SD6 | 15 | 7 |
| SD7 | 16 | 6 |
| SD8 | 17 | 5 |
| SD9 | 18 | 4 |
| SD10 | 19 | 2 |
| SD11 | 54 | 1 |
| SD12 | 20 | 35 |
| SD13 | 21 | 34 |
| SD14 | 22 | 32 |
| SD15 | 23 | 31 |
| DAC_CLK | 26 | 29 |

## One HAT for all PICO-format boards

The signals sit on the **same header positions** as on the [ESP32-P4-ETH](../eth/), [Pico](../pico/),
[WIFI6](../wifi6/), [WIFI6-DB](../wifi6_db/) and [Core-DEV-KIT](../core_dev_kit/); only the GPIO numbers differ.
A DAC board wired to these positions fits all five. Leave header pins 19/20 unconnected.
