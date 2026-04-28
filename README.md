# Home Assistant MCP Server
# Model Context Protocol server for Home Assistant integration

A comprehensive MCP server that provides AI assistants with full control over Home Assistant entities, automations, and system management.

## Features

- **Entity Control**: Lights, switches, climate, covers, media players
- **Automation Management**: Create, edit, and manage automations
- **System Monitoring**: Real-time state updates and history
- **Configuration**: YAML editing, add-on management, HACS integration
- **Natural Language**: AI can understand and execute complex home automation commands

## Quick Setup

### Prerequisites

1. **Home Assistant Instance**: Running and accessible
2. **Long-lived Access Token**:
   - Go to Home Assistant → Profile → Long-lived access tokens
   - Create a new token and copy it

### Installation

```bash
# Install with uv (recommended)
pip install uv
uv pip install git+https://github.com/homeassistant-ai/ha-mcp.git

# Or install globally
pip install git+https://github.com/homeassistant-ai/ha-mcp.git
```

### Configuration

Create a `.env` file in this directory:

```bash
# Home Assistant connection details
HOMEASSISTANT_URL=http://homeassistant.local:8123
HOMEASSISTANT_TOKEN=your_long_lived_access_token_here

# Optional: Logging level (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL=INFO
```

### Validation

Before running, validate your configuration:

```bash
# Validate configuration
python config_validator.py

# Run health check
python health_check.py

# Test connection
python test_connection.py
```

### For VS Code Integration

1. **Install VS Code Extension**: GitHub Copilot Chat
2. **Configure MCP**: Use the setup wizard at https://homeassistant-ai.github.io/ha-mcp/setup/
3. **Or manually edit**: `.vscode/settings.json`

```json
{
  "github.copilot.chat.modelContextProtocol.servers": {
    "home-assistant": {
      "command": "uvx",
      "args": ["ha-mcp"],
      "env": {
        "HOMEASSISTANT_URL": "http://homeassistant.local:8123",
        "HOMEASSISTANT_TOKEN": "your_token_here"
      }
    }
  }
}
```

### Alternative: Home Assistant Add-on

If you have Home Assistant OS/Supervised:

1. **Add Repository**: `https://github.com/homeassistant-ai/ha-mcp`
2. **Install Add-on**: "Home Assistant MCP Server"
3. **Configure**: Add your HA URL and token
4. **Start**: The add-on will be available at `http://homeassistant.local:8123/hass-mcp`

## Usage Examples

Once configured, you can ask your AI assistant to:

### Entity Control
- "Turn on the living room lights"
- "Set the thermostat to 72°F"
- "Close all the bedroom blinds"

### Automation Creation
- "Create an automation that turns on the porch light at sunset"
- "Make a routine for bedtime that dims all lights and locks doors"

### System Monitoring
- "What's the current temperature in the kitchen?"
- "Show me all devices that are currently on"
- "What's the energy usage today?"

### Configuration
- "Add a new automation for when I arrive home"
- "Update the dashboard to show weather"
- "Install the HACS integration for my smart lock"

## Project Structure

```
ha_remote/
├── .env                    # Environment configuration (not committed)
├── .gitignore             # Git ignore rules
├── README.md              # This file
├── requirements.txt       # Python dependencies
├── config_validator.py    # Configuration validation
├── health_check.py        # System health monitoring
├── logging_config.py      # Centralized logging configuration
├── test_connection.py     # Connection testing script
├── mcp_config.json        # VS Code MCP server configuration
├── docs/                   # Documentation files
│   ├── API_REFERENCE.md
│   ├── CHANGELOG.md
│   ├── CONTRIBUTING.md
│   ├── CUSTOMIZATION.md
│   ├── DEPLOYMENT.md
│   ├── DEVELOPMENT.md
│   ├── SETUP.md
│   └── TROUBLESHOOTING.md
└── logs/                  # Log files (auto-created)
    └── ha_mcp_server.log
```

## Components

### Core Scripts

- **`config_validator.py`**: Validates configuration before startup
- **`health_check.py`**: Monitors system health and connectivity
- **`logging_config.py`**: Centralized logging configuration
- **`test_connection.py`**: Tests Home Assistant connection

### Configuration Files

- **`.env`**: Environment variables (sensitive data)
- **`mcp_config.json`**: VS Code MCP server configuration
- **`requirements.txt`**: Python package dependencies

### Logs

- **`logs/ha_mcp_server.log`**: Application logs with rotation

## Troubleshooting

### Configuration Issues

**Validation Errors:**
```bash
python config_validator.py
```
This will check for common configuration problems and provide specific error messages.

**Environment Variables:**
- Ensure `HOMEASSISTANT_URL` includes the protocol (http/https)
- Verify `HOMEASSISTANT_TOKEN` is a valid long-lived access token
- Check that `.env` file exists and is properly formatted

### Connection Issues

**Network Connectivity:**
```bash
python health_check.py
```
This will test your connection to Home Assistant and show detailed diagnostics.

**Common Problems:**
- **401 Unauthorized**: Check your access token is valid and not expired
- **Connection Timeout**: Verify Home Assistant URL and network connectivity
- **SSL Errors**: Ensure you're using the correct protocol (http/https)

### VS Code Integration

**MCP Not Appearing:**
- Restart VS Code after configuration changes
- Check that GitHub Copilot Chat extension is installed and updated
- Verify the MCP server command is correct in `.vscode/settings.json`

**Server Not Starting:**
- Run `uvx ha-mcp --help` to test if the server can start
- Check the VS Code output panel for error messages
- Ensure all required environment variables are set

### Performance Issues

**High CPU/Memory Usage:**
```bash
python health_check.py
```
Check system resource usage and identify bottlenecks.

**Slow Response Times:**
- Increase `API_TIMEOUT` in your `.env` file
- Check Home Assistant performance
- Reduce logging level to improve performance

### Logs and Debugging

**Enable Debug Logging:**
```bash
LOG_LEVEL=DEBUG
```
Add this to your `.env` file for detailed logging.

**View Logs:**
- Check `logs/ha_mcp_server.log` for detailed server logs
- VS Code output panel shows MCP server startup messages
- Use `python test_connection.py` for connection diagnostics

### Reset and Recovery

**Clean Restart:**
```bash
# Remove virtual environment
rm -rf .venv

# Reinstall dependencies
uv venv
uv pip install git+https://github.com/homeassistant-ai/ha-mcp.git

# Validate configuration
python config_validator.py
```

**Factory Reset:**
```bash
# Remove all generated files
rm -rf .venv logs/ .env

# Restore from template
cp .env.example .env

# Reinstall
uv venv
uv pip install git+https://github.com/homeassistant-ai/ha-mcp.git
```

## Advanced Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `HOMEASSISTANT_URL` | Yes | - | Full URL to your Home Assistant instance |
| `HOMEASSISTANT_TOKEN` | Yes | - | Long-lived access token |
| `LOG_LEVEL` | No | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL) |
| `MCP_SERVER_NAME` | No | `home-assistant` | Name for the MCP server in VS Code |
| `API_TIMEOUT` | No | `30` | Timeout in seconds for API calls |

### Custom Tools

The MCP server supports custom tools for extending functionality. See the [official documentation](https://github.com/homeassistant-ai/ha-mcp) for details on creating custom tools.

### Remote Access

For secure remote access without exposing Home Assistant directly:

1. **Webhook Proxy**: Use services like ngrok or cloudflare tunnel
2. **VPN**: Set up WireGuard or OpenVPN for secure access
3. **Reverse Proxy**: Configure nginx/caddy with SSL termination
4. **Home Assistant Cloud**: Use the official cloud service

## Architecture

### System Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   VS Code       │    │   MCP Server     │    │ Home Assistant  │
│   Copilot Chat  │◄──►│   (ha-mcp)       │◄──►│   Instance      │
│                 │    │                  │    │                 │
│ • Natural Lang  │    │ • Entity Control │    │ • Entities      │
│ • AI Assistant  │    │ • Automations    │    │ • Automations   │
│ • Code Actions  │    │ • Configuration  │    │ • History       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              ▲
                              │
                       ┌──────────────────┐
                       │  Validation &    │
                       │  Monitoring      │
                       │                  │
                       │ • config_validator│
                       │ • health_check    │
                       │ • logging_config  │
                       └──────────────────┘
```

### Component Responsibilities

- **MCP Server (ha-mcp)**: Core Model Context Protocol implementation
- **config_validator.py**: Pre-flight configuration validation
- **health_check.py**: System monitoring and diagnostics
- **logging_config.py**: Centralized logging infrastructure
- **test_connection.py**: Connection testing and validation

### Data Flow

1. **User Request** → VS Code Copilot Chat
2. **Natural Language** → MCP Protocol translation
3. **API Calls** → Home Assistant REST API
4. **Response** → Formatted back to user

## API Reference

### Core MCP Tools

The server provides the following MCP tools:

#### Entity Management
- `get_entity_states`: Get current state of all entities
- `control_entity`: Control entity state (turn on/off, set value)
- `get_entity_history`: Retrieve entity state history

#### Automation Management
- `list_automations`: Get all automations
- `create_automation`: Create new automation
- `update_automation`: Modify existing automation
- `delete_automation`: Remove automation

#### Configuration
- `get_configuration`: Retrieve HA configuration
- `update_configuration`: Modify configuration files
- `restart_home_assistant`: Restart HA instance

#### System Monitoring
- `get_system_info`: Get HA system information
- `get_logbook_entries`: Retrieve logbook entries
- `get_energy_usage`: Get energy consumption data

### Tool Parameters

Each tool accepts specific parameters. See the [MCP documentation](https://modelcontextprotocol.io/specification) for detailed parameter specifications.

## Development

### Prerequisites

- Python 3.8+
- uv package manager
- Home Assistant instance for testing
- VS Code with GitHub Copilot Chat extension

### Development Setup

```bash
# Clone and setup
git clone <repository-url>
cd ha_remote

# Install dependencies
uv venv
uv pip install -r requirements.txt

# Install in development mode
uv pip install -e .
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest test_connection.py

# Run with coverage
uv run pytest --cov=. --cov-report=html
```

### Code Quality

```bash
# Format code
uv run black .

# Lint code
uv run flake8 .

# Type checking
uv run mypy .
```

### Adding New Features

1. **Create Feature Branch**: `git checkout -b feature/new-feature`
2. **Implement Changes**: Follow existing code patterns
3. **Add Tests**: Create comprehensive test coverage
4. **Update Documentation**: Update README and docstrings
5. **Submit PR**: Create pull request with description

## Deployment

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 3000

CMD ["python", "-m", "ha_mcp.server"]
```

### Systemd Service

Create `/etc/systemd/system/ha-mcp.service`:

```ini
[Unit]
Description=Home Assistant MCP Server
After=network.target

[Service]
Type=simple
User=ha-mcp
WorkingDirectory=/opt/ha-mcp
ExecStart=/opt/ha-mcp/venv/bin/python -m ha_mcp.server
Restart=always

[Install]
WantedBy=multi-user.target
```

### Kubernetes Deployment

See `k8s/` directory for Kubernetes manifests.

## Security

### Best Practices

1. **Token Management**: Use long-lived tokens with minimal permissions
2. **Network Security**: Use HTTPS for all connections
3. **Access Control**: Limit token scope to necessary entities
4. **Monitoring**: Enable logging and monitor for suspicious activity

### Security Checklist

- [ ] Environment variables not committed to version control
- [ ] HTTPS enabled for Home Assistant
- [ ] Token has minimal required permissions
- [ ] Firewall rules restrict access
- [ ] Logs monitored for security events

## Contributing

### Code of Conduct

This project follows a code of conduct to ensure a welcoming environment for all contributors.

### How to Contribute

1. **Fork** the repository
2. **Create** a feature branch
3. **Make** your changes
4. **Test** thoroughly
5. **Submit** a pull request

### Commit Guidelines

- Use clear, descriptive commit messages
- Reference issue numbers when applicable
- Keep commits focused on single changes

### Testing Requirements

- All new code must include tests
- Existing tests must pass
- Code coverage must not decrease

## Resources

- [API Reference](docs/API_REFERENCE.md) - Complete API documentation
- [Development Guide](docs/DEVELOPMENT.md) - Development setup and workflow
- [Deployment Guide](docs/DEPLOYMENT.md) - Production deployment options
- [Troubleshooting Guide](docs/TROUBLESHOOTING.md) - Common issues and solutions
- [Contributing Guide](docs/CONTRIBUTING.md) - How to contribute
- [Changelog](docs/CHANGELOG.md) - Version history and changes
- [Customization Guide](docs/CUSTOMIZATION.md) - Custom setup and configuration
- [Setup Guide](docs/SETUP.md) - Setup and installation details
- [Home Assistant Documentation](https://www.home-assistant.io/)
- [MCP Protocol Specification](https://modelcontextprotocol.io/)
- [VS Code Copilot Chat](https://marketplace.visualstudio.com/items?itemName=GitHub.copilot-chat)
- [GitHub Repository](https://github.com/homeassistant-ai/ha-mcp)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Issues**: [GitHub Issues](https://github.com/homeassistant-ai/ha-mcp/issues)
- **Discussions**: [GitHub Discussions](https://github.com/homeassistant-ai/ha-mcp/discussions)
- **Documentation**: [Official Docs](https://homeassistant-ai.github.io/ha-mcp/)

### Build Without Flashing

```bash
esphome compile esphome/ha_controller.yaml
```

### Clean Build

```bash
esphome clean esphome/ha_controller.yaml
esphome run esphome/ha_controller.yaml
```

## Next Steps

1. **Add UI Pages**: Modify the `display:` section in `ha_controller.yaml` to create custom dashboard pages
2. **Add Sensors**: Integrate temperature, humidity, motion sensors, etc.
3. **Add Controls**: Add buttons, switches, and sliders for controlling Home Assistant entities
4. **Customize Display**: Create a multi-page interface with charts, status indicators, and controls

## Example: Adding a Button Control

```yaml
binary_sensor:
  - platform: homeassistant
    entity_id: "light.living_room"
    id: living_room_light
```

## Troubleshooting

### Device not found
- Check USB connection
- Install CH340 drivers if using default Waveshare USB cable
- Try different USB port

### Touch not working
- Verify I2C address: Run `esphome logs` and check for device discovery
- Check GPIO connections for SDA/SCL

### Display not showing
- Verify SPI pins and CS/DC/RESET pins
- Check for correct ILI9488 model selection

## Resources

- [ESPHome Documentation](https://esphome.io/)
- [ESPHome Home Assistant Integration](https://www.home-assistant.io/integrations/esphome/)
- [Waveshare ESP32-S3 Documentation](https://www.waveshare.com/wiki/ESP32-S3-Touch-LCD-5)
- [ILI9488 Display Guide](https://esphome.io/components/display/ili9xxx.html)

## License

MIT License - feel free to modify and extend this project
