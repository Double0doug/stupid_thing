# Home Assistant MCP Server - Development Guide

## Overview

This guide provides comprehensive information for developers who want to contribute to, extend, or maintain the Home Assistant MCP Server project.

## Development Environment Setup

### Prerequisites

- **Python**: 3.8 or higher
- **Package Manager**: uv (recommended) or pip
- **Git**: For version control
- **Home Assistant**: Instance for testing (local or remote)
- **VS Code**: With GitHub Copilot Chat extension (optional but recommended)

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/homeassistant-ai/ha-mcp.git
cd ha-mcp

# Create virtual environment
uv venv

# Install dependencies
uv pip install -r requirements.txt

# Install in development mode
uv pip install -e .

# Verify installation
uv run python -c "import ha_mcp; print('Installation successful')"
```

### Development Dependencies

For full development setup, install additional packages:

```bash
# Testing and quality tools
uv pip install pytest pytest-asyncio pytest-cov black flake8 mypy pre-commit

# Documentation
uv pip install sphinx sphinx-rtd-theme

# Development tools
uv pip install ipython jupyter
```

## Project Structure

```
ha_remote/
├── src/ha_mcp/              # Main package
│   ├── __init__.py         # Package initialization
│   ├── server.py           # MCP server implementation
│   ├── tools/              # MCP tools
│   │   ├── __init__.py
│   │   ├── entity_tools.py # Entity management tools
│   │   ├── automation_tools.py
│   │   ├── config_tools.py
│   │   └── system_tools.py
│   ├── utils/              # Utility modules
│   │   ├── __init__.py
│   │   ├── validation.py   # Input validation
│   │   ├── caching.py      # Response caching
│   │   └── rate_limiting.py
│   └── types.py            # Type definitions
├── tests/                  # Test suite
│   ├── __init__.py
│   ├── test_entity_tools.py
│   ├── test_automation_tools.py
│   ├── test_config_tools.py
│   ├── test_system_tools.py
│   ├── test_validation.py
│   └── fixtures/           # Test fixtures
├── docs/                   # Documentation
│   ├── api_reference.md
│   ├── development.md
│   └── examples/
├── scripts/                # Development scripts
│   ├── setup_dev.py       # Development environment setup
│   ├── test_all.py        # Run all tests
│   └── generate_docs.py   # Documentation generation
├── .env.example           # Environment template
├── pyproject.toml         # Project configuration
├── requirements.txt       # Dependencies
├── requirements-dev.txt   # Development dependencies
├── setup.py               # Package setup
├── tox.ini               # Testing configuration
└── .pre-commit-config.yaml # Pre-commit hooks
```

## Code Organization

### Main Components

#### Server (`server.py`)
- MCP protocol implementation
- Tool registration and routing
- Error handling and logging
- Server lifecycle management

#### Tools (`tools/`)
- **Entity Tools**: Entity state management and control
- **Automation Tools**: Automation creation, modification, deletion
- **Configuration Tools**: HA configuration file management
- **System Tools**: System monitoring and diagnostics

#### Utilities (`utils/`)
- **Validation**: Input validation and sanitization
- **Caching**: Response caching for performance
- **Rate Limiting**: API rate limiting implementation

### Coding Standards

#### Python Style Guide
- Follow PEP 8 style guidelines
- Use type hints for all function parameters and return values
- Write comprehensive docstrings using Google style
- Maximum line length: 88 characters (Black formatter default)

#### Naming Conventions
```python
# Classes: PascalCase
class HomeAssistantClient:
    pass

# Functions and methods: snake_case
def get_entity_state(entity_id: str) -> dict:
    pass

# Constants: UPPER_CASE
MAX_RETRIES = 3
DEFAULT_TIMEOUT = 30

# Private members: leading underscore
class MyClass:
    def __init__(self):
        self._private_attr = None
```

#### Import Organization
```python
# Standard library imports
import os
import sys
from typing import Dict, List, Optional

# Third-party imports
import aiohttp
import yaml

# Local imports
from .utils.validation import validate_entity_id
from .types import EntityState
```

## Development Workflow

### 1. Create Feature Branch

```bash
# Create and switch to feature branch
git checkout -b feature/new-entity-tool

# Push branch to remote
git push -u origin feature/new-entity-tool
```

### 2. Implement Changes

Follow the established patterns:

```python
# Example: New entity tool
from typing import Dict, Any
from .base_tool import BaseTool

class GetEntityAttributesTool(BaseTool):
    """Tool for retrieving entity attributes."""

    name = "get_entity_attributes"
    description = "Get attributes for a specific entity"

    async def execute(self, entity_id: str) -> Dict[str, Any]:
        """Execute the tool."""
        # Validate input
        if not self._validate_entity_id(entity_id):
            raise ValueError(f"Invalid entity ID: {entity_id}")

        # Get entity state
        state = await self.client.get_entity_state(entity_id)

        return {
            "entity_id": entity_id,
            "attributes": state.get("attributes", {}),
            "success": True
        }
```

### 3. Write Tests

Create comprehensive tests for new functionality:

```python
# tests/test_entity_tools.py
import pytest
from unittest.mock import AsyncMock, MagicMock

from ha_mcp.tools.entity_tools import GetEntityAttributesTool

class TestGetEntityAttributesTool:
    @pytest.fixture
    def tool(self):
        return GetEntityAttributesTool()

    @pytest.mark.asyncio
    async def test_successful_execution(self, tool):
        # Mock client
        tool.client = AsyncMock()
        tool.client.get_entity_state.return_value = {
            "attributes": {"brightness": 255, "friendly_name": "Test Light"}
        }

        result = await tool.execute("light.test")

        assert result["success"] is True
        assert result["entity_id"] == "light.test"
        assert "brightness" in result["attributes"]

    @pytest.mark.asyncio
    async def test_invalid_entity_id(self, tool):
        with pytest.raises(ValueError, match="Invalid entity ID"):
            await tool.execute("invalid_entity_id")
```

### 4. Run Tests

```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_entity_tools.py

# Run with coverage
uv run pytest --cov=src/ha_mcp --cov-report=html

# Run specific test
uv run pytest tests/test_entity_tools.py::TestGetEntityAttributesTool::test_successful_execution
```

### 5. Code Quality Checks

```bash
# Format code
uv run black src/ tests/

# Lint code
uv run flake8 src/ tests/

# Type checking
uv run mypy src/

# Run pre-commit hooks
uv run pre-commit run --all-files
```

### 6. Update Documentation

```python
# Update docstrings
def get_entity_attributes(entity_id: str) -> Dict[str, Any]:
    """Get attributes for a specific entity.

    This function retrieves all attributes for the specified entity,
    including device-specific properties and metadata.

    Args:
        entity_id: The entity ID to query (e.g., "light.living_room")

    Returns:
        Dictionary containing entity attributes

    Raises:
        ValueError: If entity_id is invalid
        HomeAssistantError: If API call fails

    Example:
        >>> attributes = await get_entity_attributes("light.living_room")
        >>> print(attributes["brightness"])
        255
    """
```

### 7. Commit Changes

```bash
# Stage changes
git add .

# Commit with descriptive message
git commit -m "feat: Add get_entity_attributes tool

- Add new GetEntityAttributesTool class
- Implement entity attribute retrieval
- Add comprehensive tests
- Update documentation

Closes #123"

# Push changes
git push
```

### 8. Create Pull Request

Use the pull request template and provide:
- Clear description of changes
- Link to related issues
- Screenshots/videos for UI changes
- Test results and coverage reports

## Testing Strategy

### Unit Tests
- Test individual functions and methods
- Mock external dependencies
- Cover happy path and error cases
- Aim for 80%+ code coverage

### Integration Tests
- Test interaction between components
- Use test Home Assistant instance
- Verify end-to-end functionality

### Manual Testing
- Test with real Home Assistant instance
- Verify VS Code integration
- Test error scenarios

### Test Fixtures

```python
# tests/fixtures/mock_ha_responses.py
import pytest

@pytest.fixture
def mock_entity_state():
    return {
        "entity_id": "light.living_room",
        "state": "on",
        "attributes": {
            "brightness": 255,
            "friendly_name": "Living Room Light",
            "supported_features": 1
        },
        "last_changed": "2024-01-01T12:00:00Z",
        "last_updated": "2024-01-01T12:00:00Z"
    }

@pytest.fixture
def mock_automation_config():
    return {
        "id": "automation.test",
        "alias": "Test Automation",
        "trigger": [{"platform": "time", "at": "12:00:00"}],
        "action": [{"service": "light.turn_on", "entity_id": "light.test"}]
    }
```

## Debugging and Troubleshooting

### Common Issues

#### Import Errors
```bash
# Check Python path
python -c "import sys; print(sys.path)"

# Verify package installation
uv pip list | grep ha-mcp

# Reinstall package
uv pip uninstall ha-mcp
uv pip install -e .
```

#### Connection Issues
```bash
# Test Home Assistant connection
python test_connection.py

# Check environment variables
echo $HOMEASSISTANT_URL
echo $HOMEASSISTANT_TOKEN

# Verify token permissions
curl -H "Authorization: Bearer $HOMEASSISTANT_TOKEN" $HOMEASSISTANT_URL/api/
```

#### VS Code Integration Issues
```bash
# Check MCP server logs
tail -f logs/ha_mcp_server.log

# Test MCP server directly
uvx ha-mcp --help

# Restart VS Code
# Check extension is enabled
# Verify settings.json syntax
```

### Logging

Enable debug logging for troubleshooting:

```bash
# Set log level
export LOG_LEVEL=DEBUG

# Run with verbose output
uv run python -m ha_mcp.server --verbose
```

### Performance Profiling

```python
import cProfile
import pstats

def profile_function():
    # Code to profile
    pass

cProfile.run('profile_function()', 'profile.stats')
p = pstats.Stats('profile.stats')
p.sort_stats('cumulative').print_stats(10)
```

## Contributing Guidelines

### Code Review Process

1. **Automated Checks**: CI runs tests, linting, and type checking
2. **Peer Review**: At least one maintainer reviews changes
3. **Approval**: Changes approved by maintainer
4. **Merge**: Squash merge with descriptive commit message

### Release Process

1. **Version Bump**: Update version in `pyproject.toml`
2. **Changelog**: Update CHANGELOG.md
3. **Tag Release**: Create git tag
4. **Publish**: Upload to PyPI
5. **Announce**: Create GitHub release

### Security Considerations

- Never commit sensitive data (tokens, passwords, keys)
- Use environment variables for configuration
- Validate all inputs to prevent injection attacks
- Implement rate limiting to prevent abuse
- Log security events appropriately

## Advanced Topics

### Custom Tool Development

Create custom tools by extending the BaseTool class:

```python
from typing import Dict, Any
from ha_mcp.tools.base import BaseTool

class CustomTool(BaseTool):
    """Custom tool implementation."""

    name = "custom_tool"
    description = "Description of custom tool"

    def __init__(self, client):
        super().__init__(client)
        # Custom initialization

    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the custom tool logic."""
        # Implementation here
        return {"result": "success"}
```

### Plugin Architecture

The MCP server supports plugins for extensibility:

```python
# plugins/my_plugin.py
from ha_mcp.plugins.base import Plugin

class MyPlugin(Plugin):
    """Custom plugin."""

    def register_tools(self):
        return [CustomTool(self.client)]

    def register_routes(self):
        return []  # Custom routes if needed
```

### Performance Optimization

- Use async/await for I/O operations
- Implement caching for frequently accessed data
- Use connection pooling for HTTP requests
- Profile and optimize slow operations
- Implement pagination for large result sets

## Resources

- [Home Assistant Developer Documentation](https://developers.home-assistant.io/)
- [MCP Protocol Specification](https://modelcontextprotocol.io/specification)
- [Python Asyncio Documentation](https://docs.python.org/3/library/asyncio.html)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [pytest Documentation](https://docs.pytest.org/)

## Getting Help

- **Issues**: [GitHub Issues](https://github.com/homeassistant-ai/ha-mcp/issues)
- **Discussions**: [GitHub Discussions](https://github.com/homeassistant-ai/ha-mcp/discussions)
- **Documentation**: [Official Docs](https://homeassistant-ai.github.io/ha-mcp/)
- **Community**: [Home Assistant Community Forums](https://community.home-assistant.io/)