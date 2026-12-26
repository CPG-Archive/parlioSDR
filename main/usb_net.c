// parlioSDR: USB-Netzwerkschnittstelle (USB-NCM), siehe usb_net.h

#include "usb_net.h"

#include <stdlib.h>
#include <string.h>
#include "esp_log.h"
#include "esp_mac.h"
#include "esp_netif.h"
#include "esp_netif_defaults.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "tinyusb.h"
#include "tinyusb_default_config.h"
#include "tinyusb_net.h"
#include "tusb.h"                 // tud_mounted()

static const char *TAG = "usb_net";

static esp_netif_t *s_netif = NULL;
static volatile bool s_host_up = false;

// --- lwIP -> USB: ein Ethernet-Rahmen an den Host --------------------------------------------
static esp_err_t netif_transmit(void *h, void *buffer, size_t len)
{
    (void)h;
    if (len > UINT16_MAX) return ESP_ERR_INVALID_SIZE;
    // sync: TinyUSB kopiert den Rahmen in seinen NTB-Puffer, danach gehoert der Puffer wieder lwIP
    esp_err_t err = tinyusb_net_send_sync(buffer, (uint16_t)len, NULL, pdMS_TO_TICKS(100));
    if (err != ESP_OK) ESP_LOGD(TAG, "Senden fehlgeschlagen: %s", esp_err_to_name(err));
    return ESP_OK;                     // verlorene Rahmen behandelt TCP, lwIP soll nicht haengen
}

static void netif_free_rx(void *h, void *buffer)
{
    (void)h;
    free(buffer);
}

// --- USB -> lwIP: Rahmen vom Host (laeuft im TinyUSB-Task) -----------------------------------
static esp_err_t usb_recv(void *buffer, uint16_t len, void *ctx)
{
    (void)ctx;
    if (!s_netif) return ESP_OK;
    s_host_up = true;                  // erster Rahmen vom Host: Verbindung ist in Betrieb
    void *copy = malloc(len);          // TinyUSB gibt seinen Puffer nach dem Callback zurueck
    if (!copy) return ESP_ERR_NO_MEM;
    memcpy(copy, buffer, len);
    return esp_netif_receive(s_netif, copy, len, NULL);   // lwIP gibt copy ueber netif_free_rx frei
}

static void usb_net_init_cb(void *ctx)
{
    (void)ctx;
    s_host_up = true;
    ESP_LOGI(TAG, "Host hat die USB-Netzwerkschnittstelle aktiviert");
}

esp_err_t usb_net_start(void)
{
    if (s_netif) return ESP_OK;

    // MAC-Adressen: aus der Ethernet-MAC abgeleitet, lokal verwaltet (Bit 1 im ersten Byte),
    // eine fuer die ESP-Seite (lwIP), eine fuer die Host-Seite (wird dem Host per USB gemeldet).
    uint8_t base[6] = {0};
    esp_read_mac(base, ESP_MAC_ETH);
    uint8_t mac_esp[6], mac_host[6];
    memcpy(mac_esp, base, 6);
    memcpy(mac_host, base, 6);
    mac_esp[0]  = (uint8_t)((base[0] | 0x02) & 0xFE);
    mac_host[0] = (uint8_t)((base[0] | 0x02) & 0xFE);
    mac_esp[5]  = (uint8_t)(base[5] + 1);
    mac_host[5] = (uint8_t)(base[5] + 2);

    // lwIP-Schnittstelle "usb" mit DHCP-Server
    esp_netif_ip_info_t ip = {0};
    ip.ip.addr = esp_ip4addr_aton(USB_NET_IP);
    ip.netmask.addr = esp_ip4addr_aton(USB_NET_NETMASK);
    ip.gw.addr = 0;
    esp_netif_inherent_config_t base_cfg = {
        .flags = ESP_NETIF_DHCP_SERVER | ESP_NETIF_FLAG_AUTOUP,
        .ip_info = &ip,
        .if_key = "USB_NCM",
        .if_desc = "usb ncm",
        .route_prio = 5,                 // niedriger als Ethernet: Standardroute bleibt im LAN
    };
    esp_netif_driver_ifconfig_t drv_cfg = {
        .handle = (void *)1,             // nur != NULL noetig, die Funktionen brauchen keinen Kontext
        .transmit = netif_transmit,
        .driver_free_rx_buffer = netif_free_rx,
    };
    esp_netif_config_t cfg = {
        .base = &base_cfg,
        .driver = &drv_cfg,
        .stack = ESP_NETIF_NETSTACK_DEFAULT_ETH,   // Ethernet-Rahmen, wie bei NCM ueblich
    };
    s_netif = esp_netif_new(&cfg);
    if (!s_netif) { ESP_LOGE(TAG, "esp_netif_new fehlgeschlagen"); return ESP_FAIL; }
    esp_netif_set_mac(s_netif, mac_esp);

    // DHCP-Server: keinen Router anbieten, sonst legt der Host eine zweite Standardroute ueber den ESP
    esp_netif_dhcps_stop(s_netif);
    uint8_t offer_router = 0;
    esp_netif_dhcps_option(s_netif, ESP_NETIF_OP_SET, ESP_NETIF_ROUTER_SOLICITATION_ADDRESS,
                           &offer_router, sizeof(offer_router));
    esp_netif_set_ip_info(s_netif, &ip);
    esp_netif_dhcps_start(s_netif);

    // TinyUSB: High-Speed-Port (Voreinstellung auf dem P4). Der USB-Task laeuft auf Core 0 -
    // Core 1 gehoert dem DSP (duc.c), ein Empfang dort kaeme zu spaet (wie beim net-Task).
    tinyusb_config_t tusb_cfg = TINYUSB_DEFAULT_CONFIG();
    tusb_cfg.task = TINYUSB_TASK_CUSTOM(4096, 6, 0);
    esp_err_t err = tinyusb_driver_install(&tusb_cfg);
    if (err != ESP_OK) { ESP_LOGE(TAG, "tinyusb_driver_install: %s", esp_err_to_name(err)); return err; }

    // NCM-Klasse ERST NACH tinyusb_driver_install() einrichten: die Installation setzt die
    // String-Deskriptoren zurueck und loescht dabei den MAC-String, den tinyusb_net_init() eintraegt.
    // Ohne ihn meldet Linux "cdc_ncm: failed to get mac address" / "bind() failure".
    tinyusb_net_config_t net_cfg = {
        .on_recv_callback = usb_recv,
        .free_tx_buffer = NULL,
        .on_init_callback = usb_net_init_cb,
        .user_context = NULL,
    };
    memcpy(net_cfg.mac_addr, mac_host, 6);
    err = tinyusb_net_init(&net_cfg);
    if (err != ESP_OK) { ESP_LOGE(TAG, "tinyusb_net_init: %s", esp_err_to_name(err)); return err; }

    esp_netif_action_start(s_netif, NULL, 0, NULL);
    esp_netif_action_connected(s_netif, NULL, 0, NULL);
    ESP_LOGI(TAG, "USB-NCM gestartet: ESP %s/%s, DHCP-Server fuer den Host aktiv", USB_NET_IP, USB_NET_NETMASK);
    return ESP_OK;
}

esp_netif_t *usb_net_netif(void) { return s_netif; }
// tud_network_init_cb() kommt schon waehrend tinyusb_driver_install() und damit vor tinyusb_net_init(),
// also bevor unser Callback eingetragen ist. Massgeblich sind daher: Host hat das Geraet konfiguriert
// (tud_mounted) oder schon Rahmen geschickt.
bool usb_net_host_up(void) { return s_host_up || tud_mounted(); }
