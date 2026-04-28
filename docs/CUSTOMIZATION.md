# Quick Customization Guide

## Display a Simple Dashboard

Replace the `display:` section in `ha_controller.yaml`:

```yaml
display:
  - platform: ili9xxx
    model: ILI9488
    spi_id: spi
    cs_pin: GPIO37
    dc_pin: GPIO34
    reset_pin: GPIO48
    rotation: 0
    dimensions:
      width: 480
      height: 320
    
    pages:
      - id: page_dashboard
        on_page_change:
          then:
            - logger.log: "Dashboard page loaded"
```

Then add lambda code to draw:

```yaml
interval:
  - interval: 1s
    then:
      - lambda: |-
          if (id(my_display).is_setup()) {
            id(my_display).clear();
            
            // Draw background
            id(my_display).filled_rectangle(0, 0, 480, 320, id(my_display).color_from_hex("222222"));
            
            // Draw title
            id(my_display).print(10, 10, id(font_16), id(my_display).color_from_hex("FFFFFF"), "Home Dashboard");
            
            // Draw separator line
            id(my_display).line(0, 40, 480, 40, id(my_display).color_from_hex("AAAAAA"));
          }
```

## Add a Home Assistant Light Control

Add to your config:

```yaml
homeassistant:

# In binary_sensor section:
binary_sensor:
  - platform: homeassistant
    entity_id: "light.living_room"
    id: living_room_light
    internal: false

# In switch section (to control from device):
switch:
  - platform: homeassistant
    entity_id: "light.living_room"
    id: living_room_light_switch
```

## Add Temperature Display from Home Assistant

```yaml
sensor:
  - platform: homeassistant
    entity_id: "sensor.living_room_temperature"
    id: living_room_temp
    on_value:
      then:
        - logger.log: "Temperature updated"
```

Then display it with lambda:

```yaml
interval:
  - interval: 5s
    then:
      - lambda: |-
          if (id(my_display).is_setup() && id(living_room_temp).has_state()) {
            char temp_str[16];
            snprintf(temp_str, sizeof(temp_str), "Temp: %.1f°C", 
                     id(living_room_temp).state);
            id(my_display).print(10, 100, id(font_16), 
                                 id(my_display).color_from_hex("FFFFFF"), temp_str);
          }
```

## Add Button for Page Navigation

```yaml
binary_sensor:
  - platform: gpio
    pin:
      number: GPIO0
      mode:
        input: true
        pullup: true
    name: "Page Up Button"
    filters:
      - delayed_off: 20ms
    on_press:
      then:
        - display.page.show: page_dashboard
```

## Add a Font

```yaml
font:
  - file: "gfonts://Roboto"
    id: font_16
    size: 16
  - file: "gfonts://Roboto"
    id: font_32
    size: 32
    glyphs: "!%()+=,-_.:°0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz"
```

## Enable Bluetooth for Proximity Detection

```yaml
esp32_ble_server:
  ble_ibeacon:
    uuid: 'c29ce823-e67a-4e71-bff2-abaa376428b3'
    major: 10167
    minor: 61958
    measured_power: -59dBm
```

## Add External I2C Sensor (BME280)

```yaml
sensor:
  - platform: bme280
    i2c_id: bus_a
    address: 0x77
    temperature:
      name: "BME280 Temperature"
      id: bme_temp
    humidity:
      name: "BME280 Humidity"
      id: bme_humidity
    pressure:
      name: "BME280 Pressure"
```

## Add PWM LED Control

```yaml
output:
  - platform: ledc
    channel: 0
    pin: GPIO9
    frequency: 1000Hz
    id: pwm_output

light:
  - platform: monochromatic
    name: "Backlight"
    output: pwm_output
    id: backlight
```

## Add HTTP Request (Call Home Assistant Service)

```yaml
http_request:
  useragent: esphome/device

button:
  - platform: template
    name: "Call Light Toggle"
    on_press:
      then:
        - http_request.post:
            url: http://homeassistant.local:8123/api/services/light/toggle
            headers:
              Content-Type: application/json
              Authorization: !secret ha_token
            json:
              entity_id: light.living_room
```

## Enable Bluetooth Proxy (For Thread devices, if applicable)

```yaml
bluetooth_proxy:

esp32_improv:
  authorizer: none
```

## Add System Info Display

```yaml
text_sensor:
  - platform: version
    name: "ESPHome Version"
    id: version

  - platform: wifi_info
    ssid:
      name: "WiFi SSID"
      id: wifi_ssid

interval:
  - interval: 10s
    then:
      - lambda: |-
          if (id(my_display).is_setup()) {
            if (id(wifi_ssid).has_state()) {
              id(my_display).print(10, 300, id(font_12), 
                                   id(my_display).color_from_hex("AAAAAA"), 
                                   id(wifi_ssid).state.c_str());
            }
          }
```

## Performance Optimization

For smoother display updates, adjust:

```yaml
display:
  - platform: ili9xxx
    # ... existing config ...
    auto_clear_enabled: false  # Manual clearing
    update_interval: 500ms      # Reduce update frequency
```

Then manually clear and update:

```yaml
interval:
  - interval: 500ms
    then:
      - lambda: |-
          if (id(my_display).is_setup()) {
            static uint32_t last_update = 0;
            uint32_t now = millis();
            if (now - last_update >= 500) {
              id(my_display).clear();
              // Draw content here
              id(my_display).update();
              last_update = now;
            }
          }
```

## Troubleshooting Colors

Available color methods:

```yaml
# Hex colors
id(my_display).color_from_hex("FF0000")  # Red

# RGB colors
id(my_display).color_from_rgb(255, 0, 0)  # Red

# Web colors
Color::RED
Color::GREEN
Color::BLUE
Color::WHITE
Color::BLACK
```

## More Examples

See [examples.yaml](examples.yaml) for more advanced configurations!
