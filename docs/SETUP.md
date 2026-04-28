# Waveshare ESP32-S3 Touch LCD 50 - Setup Guide

## Hardware Specifications

| Component | Spec |
|-----------|------|
| MCU | ESP32-S3 (Dual-core) |
| Display | 5.0" ILI9488 LCD |
| Resolution | 480 × 320 pixels |
| Touch Controller | CST816 Capacitive Touch |
| WiFi | 802.11b/g/n (2.4GHz) |
| Power Input | USB-C (5V/2A recommended) |

## Pin Configuration

### Display (SPI)
- **CLK**: GPIO36
- **MOSI**: GPIO35
- **MISO**: Not used
- **CS**: GPIO37
- **DC**: GPIO34
- **RESET**: GPIO48

### Touch (I2C)
- **SDA**: GPIO33
- **SCL**: GPIO32
- **INT**: GPIO21

### Power & Debug
- **USB**: USB-C (Programming & Power)
- **GND**: Multiple pads available

## Installation Steps

### 1. Install Drivers (Windows)

The Waveshare board uses a CH340 USB-to-UART converter:

1. Download [CH340 driver](http://www.wch.cn/downloads/CH341SER_EXE.html)
2. Install the driver
3. Reboot your system

### 2. Install ESPHome and Dependencies

```powershell
# Install Python 3.8 or newer (if not already installed)
# Then install ESPHome
pip install esphome
```

### 3. Configure Your Environment

Edit `esphome/secrets.yaml`:

```yaml
# WiFi SSID and password
wifi_ssid: "YOUR_SSID"
wifi_password: "YOUR_PASSWORD"

# Fallback hotspot password
fallback_password: "waveshare"

# Generate API key with:
# python -c "import secrets; print(secrets.token_hex(16))"
api_encryption_key: "your_generated_key_here"

# OTA password (for wireless updates)
ota_password: "your_ota_password"
```

### 4. Flash the Device (First Time)

**Connect the device via USB**

```bash
# From the ha_remote directory
esphome run esphome/ha_controller.yaml
```

When prompted, select your USB port. ESPHome will:
1. Compile the firmware
2. Upload to the device
3. Monitor initial output

Expected output:
```
[09:15:23][C][esp32_camera:156]: Didn't receive JPEG data in time!
[09:15:23][I][app:100]: setup() finished successfully!
[09:15:23][I][logger:243]: Log levels set to
```

### 5. Connect to WiFi

The device will create a fallback hotspot if WiFi connection fails:
- **SSID**: `Home Assistant Controller Fallback`
- **Password**: `waveshare` (or from secrets.yaml)

### 6. Add to Home Assistant

After first boot:

1. Go to **Settings → Devices & Services**
2. Look for "Discovered" or ESPHome device
3. Click to add to Home Assistant
4. Enter the API encryption key (if required)

Or manually add:
1. Install ESPHome add-on in Home Assistant
2. Go to ESPHome add-on dashboard
3. Create new device with this configuration

## Common Issues & Solutions

### Device Not Appearing in COM Ports
- **Solution**: Install CH340 drivers and restart
- Verify USB cable is data-capable (not power-only)

### Touch Not Working
Check CST816 detection:
```bash
esphome logs esphome/ha_controller.yaml
```

Look for:
```
[I][cst816:077]: CST816 initialized successfully
```

### Display Showing Only White/Black
- Verify SPI pin assignments
- Check GPIO 48 (RESET) is not held low
- Try rotating display (change rotation: 0 to rotation: 1, 2, or 3)

### WiFi Connection Issues
- Verify SSID and password in secrets.yaml
- Check WiFi signal strength at device location
- Try forcing 2.4GHz (some devices have 5GHz disabled)

### API Encryption Key Errors
Regenerate the key:
```bash
python -c "import secrets; print(secrets.token_hex(16))"
```

Update `secrets.yaml` and re-flash.

## Development Workflow

### Build & Flash New Changes
```bash
esphome run esphome/ha_controller.yaml
```

### Over-The-Air (OTA) Updates (After Initial Flash)
Once connected to WiFi and Home Assistant:
```bash
esphome run esphome/ha_controller.yaml
```

ESPHome will detect your device over the network and upload wirelessly.

### Monitor Logs
```bash
esphome logs esphome/ha_controller.yaml
```

### Clean Build
```bash
esphome clean esphome/ha_controller.yaml
esphome run esphome/ha_controller.yaml
```

## Next Steps

1. **Customize Display UI**: See [examples.yaml](examples.yaml) for multi-page displays
2. **Add Sensors**: Integrate temperature, humidity, motion sensors
3. **Create Controls**: Add buttons and switches
4. **Set Up Automations**: Create Home Assistant automations triggered by the device

## Resources

- [ESPHome ILI9488 Display Docs](https://esphome.io/components/display/ili9xxx.html)
- [ESPHome CST816 Touchscreen Docs](https://esphome.io/components/touchscreen/cst816.html)
- [ESP32-S3 Datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf)
- [Waveshare Wiki](https://www.waveshare.com/wiki/ESP32-S3-Touch-LCD-5)

## Support

For issues specific to:
- **ESPHome**: [GitHub Issues](https://github.com/esphome/esphome/issues)
- **Home Assistant**: [Community Forums](https://community.home-assistant.io/)
- **Waveshare Hardware**: [Waveshare Support](https://www.waveshare.com/wiki/Support)
