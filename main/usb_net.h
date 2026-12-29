// parlioSDR: USB-Netzwerkschnittstelle (USB-NCM) am High-Speed-USB-Port des ESP32-P4
//
// Der ESP meldet sich am Host (Raspberry Pi) als USB-Netzwerkadapter an. Darueber laufen dieselben
// TCP-Ports (Daten 1234, Steuerung 5000) und derselbe mDNS-Name wie ueber LAN. Der ESP vergibt dem
// Host per DHCP eine Adresse aus USB_NET_IP_PREFIX (ohne Router/DNS, der Host behaelt seine Route ins LAN).
//
// Hardware (ESP32-P4-Module-DEV-KIT): Jumper H3 Pin 1-2 offen -> USB_SEL high -> High-Speed-Port direkt
// auf die obere Buchse von J8. Kabel USB-A/USB-A OHNE 5-V-Ader (Board und Pi liefern beide 5 V).

#pragma once

#include <stdbool.h>
#include <stdint.h>
#include "esp_err.h"
#include "esp_netif.h"

#ifndef USB_NET_IP
#define USB_NET_IP      "192.168.7.1"     // Adresse des ESP auf der USB-Verbindung
#endif
#ifndef USB_NET_NETMASK
#define USB_NET_NETMASK "255.255.255.0"
#endif

// Startet TinyUSB (NCM, High-Speed-Port) und die zugehoerige lwIP-Schnittstelle mit DHCP-Server.
esp_err_t usb_net_start(void);

// lwIP-Schnittstelle der USB-Verbindung (NULL, wenn nicht gestartet) - z. B. fuer mDNS.
esp_netif_t *usb_net_netif(void);

// true, solange der Host das Geraet konfiguriert hat und der Bus aktiv ist.
bool usb_net_host_up(void);
