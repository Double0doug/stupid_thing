# Home Assistant MCP Server - API Reference

## Overview

The Home Assistant MCP Server provides a comprehensive set of tools for AI assistants to interact with Home Assistant through the Model Context Protocol (MCP). This document details all available tools, their parameters, and usage examples.

## Tool Categories

### 🔍 Entity Management Tools

#### `get_entity_states`

Retrieves the current state of all Home Assistant entities.

**Parameters:**
- `domain` (optional): Filter by domain (e.g., "light", "switch", "climate")
- `entity_id` (optional): Filter by specific entity ID
- `state` (optional): Filter by entity state

**Returns:**
```json
{
  "entities": [
    {
      "entity_id": "light.living_room",
      "state": "on",
      "attributes": {
        "brightness": 255,
        "friendly_name": "Living Room Light"
      },
      "last_changed": "2024-01-01T12:00:00Z"
    }
  ]
}
```

**Example Usage:**
```
"Show me all lights that are currently on"
"Get the status of the kitchen temperature sensor"
```

#### `control_entity`

Controls the state of a specific entity.

**Parameters:**
- `entity_id` (required): The entity ID to control
- `service` (required): The service to call (e.g., "turn_on", "turn_off", "set_temperature")
- `service_data` (optional): Additional data for the service call

**Returns:**
```json
{
  "success": true,
  "entity_id": "light.living_room",
  "new_state": "on"
}
```

**Example Usage:**
```
"Turn on the living room lights"
"Set the thermostat to 72 degrees"
"Close the garage door"
```

#### `get_entity_history`

Retrieves historical state data for an entity.

**Parameters:**
- `entity_id` (required): The entity ID to query
- `start_time` (optional): Start time for history (ISO format)
- `end_time` (optional): End time for history (ISO format)
- `minimal_response` (optional): Return minimal data (default: false)

**Returns:**
```json
{
  "entity_id": "sensor.temperature",
  "states": [
    {
      "state": "72.5",
      "last_changed": "2024-01-01T12:00:00Z"
    }
  ]
}
```

### 🤖 Automation Management Tools

#### `list_automations`

Lists all automations in the system.

**Parameters:**
- None

**Returns:**
```json
{
  "automations": [
    {
      "id": "automation.lights_on_sunset",
      "name": "Lights on at sunset",
      "state": "on",
      "last_triggered": "2024-01-01T18:30:00Z"
    }
  ]
}
```

#### `create_automation`

Creates a new automation.

**Parameters:**
- `automation_config` (required): Complete automation configuration in YAML format

**Returns:**
```json
{
  "success": true,
  "automation_id": "automation.new_automation",
  "message": "Automation created successfully"
}
```

**Example Usage:**
```
"Create an automation that turns on the porch light at sunset"
```

#### `update_automation`

Updates an existing automation.

**Parameters:**
- `automation_id` (required): ID of automation to update
- `automation_config` (required): Updated automation configuration

**Returns:**
```json
{
  "success": true,
  "automation_id": "automation.updated_automation",
  "message": "Automation updated successfully"
}
```

#### `delete_automation`

Deletes an automation.

**Parameters:**
- `automation_id` (required): ID of automation to delete

**Returns:**
```json
{
  "success": true,
  "automation_id": "automation.deleted_automation",
  "message": "Automation deleted successfully"
}
```

### ⚙️ Configuration Tools

#### `get_configuration`

Retrieves Home Assistant configuration information.

**Parameters:**
- `config_type` (optional): Type of config to retrieve ("core", "automations", "scenes", etc.)

**Returns:**
```json
{
  "config": {
    "latitude": 37.7749,
    "longitude": -122.4194,
    "elevation": 10,
    "unit_system": "metric"
  }
}
```

#### `update_configuration`

Updates Home Assistant configuration files.

**Parameters:**
- `file_path` (required): Path to configuration file
- `content` (required): New file content
- `backup` (optional): Create backup before update (default: true)

**Returns:**
```json
{
  "success": true,
  "file_path": "automations.yaml",
  "message": "Configuration updated successfully"
}
```

#### `restart_home_assistant`

Restarts the Home Assistant instance.

**Parameters:**
- None

**Returns:**
```json
{
  "success": true,
  "message": "Home Assistant restart initiated"
}
```

### 📊 System Monitoring Tools

#### `get_system_info`

Retrieves system information about Home Assistant.

**Parameters:**
- None

**Returns:**
```json
{
  "system_info": {
    "version": "2024.1.0",
    "installation_type": "Home Assistant OS",
    "dev": false,
    "hassio": true,
    "virtualenv": false
  }
}
```

#### `get_logbook_entries`

Retrieves logbook entries.

**Parameters:**
- `entity_id` (optional): Filter by entity
- `start_time` (optional): Start time filter
- `end_time` (optional): End time filter

**Returns:**
```json
{
  "logbook_entries": [
    {
      "when": "2024-01-01T12:00:00Z",
      "name": "Living Room Light",
      "state": "turned on",
      "entity_id": "light.living_room"
    }
  ]
}
```

#### `get_energy_usage`

Retrieves energy usage data.

**Parameters:**
- `period` (optional): Time period ("day", "week", "month")

**Returns:**
```json
{
  "energy_usage": {
    "total_kwh": 45.67,
    "by_device": {
      "light.living_room": 12.34,
      "climate.thermostat": 23.45
    }
  }
}
```

## Error Handling

All tools return standardized error responses:

```json
{
  "success": false,
  "error": {
    "code": "AUTHENTICATION_FAILED",
    "message": "Invalid access token",
    "details": "Token may be expired or invalid"
  }
}
```

### Common Error Codes

- `AUTHENTICATION_FAILED`: Invalid or expired token
- `PERMISSION_DENIED`: Insufficient permissions
- `ENTITY_NOT_FOUND`: Entity doesn't exist
- `SERVICE_NOT_FOUND`: Service doesn't exist
- `CONFIGURATION_ERROR`: Invalid configuration
- `NETWORK_ERROR`: Network connectivity issues
- `TIMEOUT_ERROR`: Request timed out

## Rate Limiting

The MCP server implements rate limiting to prevent abuse:

- **Entity Control**: 60 requests per minute
- **Configuration Changes**: 10 requests per minute
- **System Operations**: 5 requests per minute

## Authentication

All requests require a valid Home Assistant long-lived access token. The token must be provided via the `HOMEASSISTANT_TOKEN` environment variable.

## Data Types

### Entity States
- `state`: String representation of current state
- `attributes`: Dictionary of entity attributes
- `last_changed`: ISO 8601 timestamp
- `last_updated`: ISO 8601 timestamp

### Service Data
Service calls accept various data types depending on the service:
- `brightness`: Integer (0-255) for lights
- `temperature`: Float for climate devices
- `position`: Integer (0-100) for covers
- `volume_level`: Float (0.0-1.0) for media players

## Best Practices

1. **Batch Operations**: Use single requests for multiple related operations
2. **Error Handling**: Always check response success status
3. **Rate Limiting**: Respect rate limits to avoid being throttled
4. **Caching**: Cache frequently accessed data when possible
5. **Validation**: Validate entity IDs and service calls before execution

## Examples

### Complete Automation Creation
```json
{
  "automation_config": {
    "alias": "Morning Routine",
    "trigger": {
      "platform": "time",
      "at": "07:00:00"
    },
    "action": [
      {
        "service": "light.turn_on",
        "target": {
          "entity_id": "light.kitchen"
        }
      },
      {
        "service": "switch.turn_on",
        "target": {
          "entity_id": "switch.coffee_maker"
        }
      }
    ]
  }
}
```

### Complex Entity Control
```json
{
  "entity_id": "climate.living_room",
  "service": "set_temperature",
  "service_data": {
    "temperature": 72,
    "target_temp_high": 75,
    "target_temp_low": 70
  }
}
```