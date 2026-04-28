# Contributing to Home Assistant MCP Server

Thank you for your interest in contributing to the Home Assistant MCP Server! This document provides guidelines and information for contributors.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Documentation](#documentation)
- [Submitting Changes](#submitting-changes)
- [Review Process](#review-process)
- [Community](#community)

## Code of Conduct

This project follows a code of conduct to ensure a welcoming environment for all contributors. By participating, you agree to:

- Be respectful and inclusive
- Focus on constructive feedback
- Accept responsibility for mistakes
- Show empathy towards other contributors
- Help create a positive community

## Getting Started

### Prerequisites

- Python 3.8 or higher
- uv package manager
- Git
- Home Assistant instance for testing

### Development Setup

1. **Fork and Clone:**
   ```bash
   git clone https://github.com/your-username/ha-mcp.git
   cd ha-mcp
   git remote add upstream https://github.com/homeassistant-ai/ha-mcp.git
   ```

2. **Set up Development Environment:**
   ```bash
   # Install uv if not already installed
   pip install uv

   # Create virtual environment
   uv venv

   # Install dependencies
   uv pip install -r requirements.txt
   uv pip install -r requirements-dev.txt

   # Install pre-commit hooks
   uv run pre-commit install
   ```

3. **Verify Setup:**
   ```bash
   # Run tests
   uv run pytest

   # Run linter
   uv run flake8 src/

   # Run type checker
   uv run mypy src/
   ```

## Development Workflow

### 1. Choose an Issue

- Check [GitHub Issues](https://github.com/homeassistant-ai/ha-mcp/issues) for open tasks
- Look for issues labeled `good first issue` or `help wanted`
- Comment on the issue to indicate you're working on it

### 2. Create a Feature Branch

```bash
# Sync with upstream
git fetch upstream
git checkout main
git merge upstream/main

# Create feature branch
git checkout -b feature/your-feature-name
```

### 3. Implement Changes

Follow the established patterns in the codebase:

- **Entity Tools**: For entity-related operations
- **Automation Tools**: For automation management
- **Configuration Tools**: For HA configuration
- **System Tools**: For system monitoring

### 4. Write Tests

Every change should include appropriate tests:

```bash
# Run tests for your changes
uv run pytest tests/test_your_feature.py -v

# Run all tests
uv run pytest

# Check coverage
uv run pytest --cov=src/ha_mcp --cov-report=html
```

### 5. Update Documentation

- Update docstrings for any modified functions
- Add examples for new features
- Update README if needed

### 6. Commit Changes

```bash
# Stage your changes
git add .

# Commit with descriptive message
git commit -m "feat: Add new entity control tool

- Add GetEntityAttributesTool class
- Implement attribute retrieval with validation
- Add comprehensive tests
- Update API documentation

Closes #123"
```

### 7. Push and Create Pull Request

```bash
# Push your branch
git push origin feature/your-feature-name

# Create pull request on GitHub
# Fill out the PR template with details
```

## Coding Standards

### Python Style

This project follows PEP 8 with some modifications:

- **Line Length**: 88 characters (Black default)
- **Quotes**: Double quotes for strings, single for characters
- **Imports**: Organize imports according to PEP 8
- **Naming**: Use descriptive names, follow conventions

#### Example Code Structure

```python
"""
Module docstring describing the purpose.
"""

import asyncio
from typing import Dict, List, Optional
from pathlib import Path

from ha_mcp.utils.validation import validate_entity_id
from ha_mcp.types import EntityState


class EntityManager:
    """Manages Home Assistant entity operations."""

    def __init__(self, client):
        """Initialize the entity manager.

        Args:
            client: Home Assistant API client
        """
        self.client = client
        self._cache: Dict[str, EntityState] = {}

    async def get_entity_state(self, entity_id: str) -> Optional[EntityState]:
        """Get the current state of an entity.

        Args:
            entity_id: The entity ID to query

        Returns:
            Entity state or None if not found

        Raises:
            ValueError: If entity_id is invalid
        """
        if not self._is_valid_entity_id(entity_id):
            raise ValueError(f"Invalid entity ID: {entity_id}")

        # Implementation here
        return await self.client.get_entity_state(entity_id)

    def _is_valid_entity_id(self, entity_id: str) -> bool:
        """Validate entity ID format."""
        return "." in entity_id and len(entity_id.split(".")) == 2
```

### Type Hints

All code must include comprehensive type hints:

```python
from typing import Dict, List, Optional, Union, Any
from pathlib import Path

def process_entities(
    entities: List[Dict[str, Any]],
    filter_domain: Optional[str] = None
) -> Dict[str, Union[str, int]]:
    """Process entity list with optional domain filtering."""
    pass
```

### Error Handling

Use specific exceptions and provide meaningful error messages:

```python
class HomeAssistantError(Exception):
    """Base exception for Home Assistant operations."""
    pass

class AuthenticationError(HomeAssistantError):
    """Raised when authentication fails."""
    pass

class EntityNotFoundError(HomeAssistantError):
    """Raised when an entity is not found."""
    pass

async def get_entity_state(entity_id: str) -> EntityState:
    """Get entity state with proper error handling."""
    try:
        response = await self.client.get(f"/api/states/{entity_id}")
        if response.status == 404:
            raise EntityNotFoundError(f"Entity {entity_id} not found")
        elif response.status == 401:
            raise AuthenticationError("Invalid authentication token")
        return response.json()
    except aiohttp.ClientError as e:
        raise HomeAssistantError(f"Network error: {e}")
```

### Logging

Use structured logging with appropriate levels:

```python
import logging

logger = logging.getLogger(__name__)

class EntityTool:
    async def execute(self, entity_id: str):
        logger.info("Executing entity tool", extra={
            "entity_id": entity_id,
            "tool": "entity_control",
            "user_id": self.user_id
        })

        try:
            result = await self._perform_operation(entity_id)
            logger.info("Entity operation successful", extra={
                "entity_id": entity_id,
                "result": result
            })
            return result
        except Exception as e:
            logger.error("Entity operation failed", extra={
                "entity_id": entity_id,
                "error": str(e),
                "error_type": type(e).__name__
            })
            raise
```

## Testing

### Test Structure

Tests are organized by component:

```
tests/
├── __init__.py
├── conftest.py              # Shared fixtures
├── test_entity_tools.py     # Entity tool tests
├── test_automation_tools.py # Automation tool tests
├── test_config_tools.py     # Configuration tool tests
├── test_validation.py       # Validation tests
├── fixtures/
│   ├── mock_ha_responses.py # Mock HA API responses
│   └── sample_data.py       # Sample test data
└── integration/             # Integration tests
    └── test_full_workflow.py
```

### Writing Tests

Use pytest with async support:

```python
import pytest
from unittest.mock import AsyncMock, MagicMock
from ha_mcp.tools.entity_tools import GetEntityStateTool


class TestGetEntityStateTool:
    @pytest.fixture
    def tool(self):
        return GetEntityStateTool()

    @pytest.fixture
    def mock_client(self):
        client = AsyncMock()
        client.get_entity_state.return_value = {
            "entity_id": "light.living_room",
            "state": "on",
            "attributes": {"brightness": 255}
        }
        return client

    @pytest.mark.asyncio
    async def test_successful_entity_retrieval(self, tool, mock_client):
        """Test successful entity state retrieval."""
        tool.client = mock_client

        result = await tool.execute("light.living_room")

        assert result["success"] is True
        assert result["entity_id"] == "light.living_room"
        assert result["state"] == "on"
        mock_client.get_entity_state.assert_called_once_with("light.living_room")

    @pytest.mark.asyncio
    async def test_entity_not_found(self, tool, mock_client):
        """Test handling of non-existent entities."""
        mock_client.get_entity_state.side_effect = EntityNotFoundError("Entity not found")
        tool.client = mock_client

        with pytest.raises(EntityNotFoundError):
            await tool.execute("light.nonexistent")

    @pytest.mark.parametrize("invalid_id", [
        "",
        "invalid",
        "light.",
        ".living_room",
        "light.living room"  # space in entity id
    ])
    @pytest.mark.asyncio
    async def test_invalid_entity_ids(self, tool, invalid_id):
        """Test validation of entity IDs."""
        with pytest.raises(ValueError, match="Invalid entity ID"):
            await tool.execute(invalid_id)
```

### Test Coverage

Maintain high test coverage:

```bash
# Check coverage
uv run pytest --cov=src/ha_mcp --cov-report=html --cov-fail-under=90

# View coverage report
open htmlcov/index.html
```

### Integration Tests

Test complete workflows:

```python
@pytest.mark.integration
@pytest.mark.asyncio
async def test_entity_control_workflow(mock_ha_server):
    """Test complete entity control workflow."""
    # Setup mock HA server
    server = mock_ha_server

    # Create MCP client
    client = MCPClient(server.url)

    # Test entity discovery
    entities = await client.get_entity_states()
    assert len(entities) > 0

    # Test entity control
    light = next(e for e in entities if e["entity_id"].startswith("light."))
    result = await client.control_entity(light["entity_id"], "turn_on")
    assert result["success"] is True

    # Verify state change
    updated = await client.get_entity_state(light["entity_id"])
    assert updated["state"] == "on"
```

## Documentation

### Docstrings

All public functions and classes must have docstrings:

```python
def get_entity_states(
    self,
    domain: Optional[str] = None,
    state: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Get states for all entities matching criteria.

    Retrieves the current state of all Home Assistant entities that match
    the specified domain and/or state filters.

    Args:
        domain: Optional domain filter (e.g., 'light', 'switch')
        state: Optional state filter (e.g., 'on', 'off')

    Returns:
        List of entity state dictionaries

    Raises:
        HomeAssistantError: If the API request fails
        AuthenticationError: If authentication fails

    Example:
        >>> entities = await client.get_entity_states(domain="light")
        >>> len(entities)
        5

        >>> on_lights = await client.get_entity_states(state="on")
        >>> len(on_lights)
        3
    """
```

### API Documentation

Update API documentation for new tools:

```markdown
### `get_entity_attributes`

Retrieves attributes for a specific entity.

**Parameters:**
- `entity_id` (string, required): The entity ID to query

**Returns:**
```json
{
  "entity_id": "light.living_room",
  "attributes": {
    "brightness": 255,
    "friendly_name": "Living Room Light",
    "supported_features": ["BRIGHTNESS", "COLOR_TEMP"]
  },
  "success": true
}
```

**Example Usage:**
```
"Get the attributes of the living room light"
"What are the capabilities of the thermostat?"
```
```

### README Updates

Update README.md for significant changes:

- New features in the features section
- New configuration options
- Updated usage examples
- New troubleshooting information

## Submitting Changes

### Pull Request Guidelines

1. **Title**: Use conventional commit format
   - `feat:` New features
   - `fix:` Bug fixes
   - `docs:` Documentation changes
   - `refactor:` Code refactoring
   - `test:` Test additions/changes

2. **Description**: Provide detailed description including:
   - What changes were made
   - Why the changes were needed
   - How to test the changes
   - Screenshots/videos for UI changes

3. **Checklist**:
   - [ ] Tests pass locally
   - [ ] Code follows style guidelines
   - [ ] Documentation updated
   - [ ] No breaking changes without discussion

### Example PR Description

```
## Description

Add new `get_entity_attributes` tool to retrieve entity attributes and capabilities.

## Changes Made

- Added `GetEntityAttributesTool` class in `tools/entity_tools.py`
- Implemented attribute retrieval with proper validation
- Added comprehensive test suite in `tests/test_entity_tools.py`
- Updated API documentation in `API_REFERENCE.md`

## Testing

- Unit tests for success and error cases
- Integration tests with mock HA server
- Manual testing with real HA instance

## Breaking Changes

None

## Screenshots

![Tool in action](https://example.com/screenshot.png)
```

## Review Process

### Automated Checks

All PRs must pass automated checks:

- **Tests**: `pytest` with coverage requirements
- **Linting**: `flake8` for code style
- **Type Checking**: `mypy` for type safety
- **Security**: `safety` for dependency vulnerabilities

### Code Review

1. **Automated Review**: GitHub Actions run automated checks
2. **Peer Review**: At least one maintainer reviews code
3. **Approval**: Changes approved by maintainer
4. **Merge**: Squash merge with descriptive commit message

### Review Criteria

- **Functionality**: Code works as intended
- **Style**: Follows coding standards
- **Tests**: Adequate test coverage
- **Documentation**: Clear and complete
- **Performance**: No performance regressions
- **Security**: No security vulnerabilities

## Community

### Communication

- **Issues**: For bug reports and feature requests
- **Discussions**: For questions and general discussion
- **Pull Requests**: For code contributions

### Getting Help

- Check existing issues and documentation first
- Use discussions for questions
- Provide detailed information when reporting issues

### Recognition

Contributors are recognized in:
- GitHub contributor statistics
- CHANGELOG.md for significant contributions
- Release notes

## Additional Resources

- [Development Guide](DEVELOPMENT.md)
- [API Reference](API_REFERENCE.md)
- [Deployment Guide](DEPLOYMENT.md)
- [Troubleshooting Guide](TROUBLESHOOTING.md)
- [Home Assistant Documentation](https://www.home-assistant.io/)
- [MCP Protocol Specification](https://modelcontextprotocol.io/)

Thank you for contributing to the Home Assistant MCP Server! Your contributions help make home automation more accessible and powerful.