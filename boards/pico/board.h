#ifndef BOARD_PICO_H
#define BOARD_PICO_H
// --- Konfiguration Waveshare ESP32-P4-Pico ---
/*
 * PARLIO 16-Bit Pin-Belegung, Daten-Bits (D0-D15):
 */
#define SD0 2
#define SD1 3
#define SD2 4
#define SD3 5
#define SD4 6
#define SD5 14
#define SD6 15
#define SD7 16

#define SD8 17
#define SD9 18
#define SD10 19
#define SD11 54
#define SD12 20
#define SD13 21
#define SD14 22
#define SD15 23

/* Steuer-Signale: (Taktet die Daten in den DAC, wenn benötigt) */
#define DAC_CLK_PIN 26
#define ADC_CLK_PIN -1
#define DATA_VALID_PIN -1

// Board-Eigenschaften
#define BOARD_NAME "Waveshare ESP32-P4-Pico"
// Kein Ethernet-PHY: Netzwerk nur ueber USB-NCM (High-Speed-USB), keine RMII/SMI-Pins
#define BOARD_HAS_ETH 0
// I/O-Spannung GPIO39..GPIO48: LDO-Kanal und Spannung (BOARD_IO_LDO_CHAN -1 = nichts einstellen)
#define BOARD_IO_LDO_CHAN 4
#define BOARD_IO_LDO_MV   3300

#endif
