# Waveshare ESP32-P4-Core-DEV-KIT

Selection: `idf.py menuconfig` -> "parlioSDR Board". Pin assignment and board properties: [board.h](board.h).
Schematic: [ESP32-P4-Core-DEV-KIT.pdf](ESP32-P4-Core-DEV-KIT.pdf), vendor page: <https://docs.waveshare.com/ESP32-P4-Core-DEV-KIT>

## Network: USB only

The board has no Ethernet port and parlioSDR does not use WiFi, so the host connects over **USB-NCM on the USB 2.0
High-Speed port** (ESP 192.168.7.1, see the main [README](../../README.md)). `board.h` sets `BOARD_HAS_ETH 0`; the
firmware then leaves the Ethernet driver and its GPIOs alone.

| Connector | Use |
|---|---|
| 4-pin 1.25 mm connector "G D+ D- V" | **USB High-Speed: data connection to the host** (needs an adapter cable) |
| USB-C "UART" | power, flashing, console (CH343 bridge on UART0, GPIO37/38) |
| USB-C "USB" | Full-Speed port on GPIO24/25 - **not** used by parlioSDR for data |

**Do not connect the host to the USB-C socket labelled "USB"** and expect a network interface: USB-NCM runs on the
High-Speed port only.

Pin 1 of the 4-pin connector is wired **directly to the 5 V rail of the board**. If the board is also powered over
USB-C, use a cable without the 5 V wire on the High-Speed connector, otherwise two supplies are tied together.

## Pins

* Unlike on the other PICO-format boards, header pins 19/20 (`DM`/`DP`) are the **High-Speed** USB lines, in parallel
  with the 4-pin connector. Do not connect anything there.
* GPIO7/8 (`SDA`/`SCL`) carry the I2C bus of the camera/display connectors with pull-ups. Left unused.
* There is no SD card, radio chip or audio codec, so GPIO9-13, 53 and 54 are free.
* GPIO34 drives the RGB LED; it is not on the header.

## Wiring

| Signal | GPIO | Header pin |
|---|---|---|
| SD0 | 2 | 15 |
| SD1 | 3 | 14 |
| SD2 | 4 | 12 |
| SD3 | 5 | 11 |
| SD4 | 6 | 10 |
| SD5 | 9 | 9 |
| SD6 | 10 | 7 |
| SD7 | 11 | 6 |
| SD8 | 12 | 5 |
| SD9 | 13 | 4 |
| SD10 | 53 | 2 |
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
