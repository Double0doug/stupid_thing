#!/usr/bin/env python3
"""
Home Assistant MCP Server Test Script
Tests the connection to Home Assistant and MCP server functionality.
"""

import os
import sys
import asyncio
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

try:
    from homeassistant_mcp import HomeAssistantMCP
except ImportError:
    logger.error("homeassistant-mcp not installed. Run setup first:")
    logger.error("  uv pip install git+https://github.com/homeassistant-ai/ha-mcp.git")
    sys.exit(1)

# Import our config validator
try:
    from config_validator import ConfigValidator
except ImportError:
    logger.warning("config_validator.py not found - running without validation")


async def test_connection():
    """Test basic connection to Home Assistant."""
    logger.info("Testing Home Assistant MCP Server Connection")
    logger.info("=" * 50)

    # First validate configuration
    if 'config_validator' in sys.modules:
        logger.info("Validating configuration...")
        validator = ConfigValidator()
        success, errors, warnings = validator.validate_all()

        if errors:
            logger.error("Configuration validation failed:")
            for error in errors:
                logger.error(f"  - {error}")
            return False

        if warnings:
            logger.warning("Configuration warnings:")
            for warning in warnings:
                logger.warning(f"  - {warning}")

        if success:
            logger.info("Configuration validation passed")
        else:
            logger.error("Configuration validation failed")
            return False

    # Load environment variables
    hass_url = os.getenv('HOMEASSISTANT_URL')
    hass_token = os.getenv('HOMEASSISTANT_TOKEN')

    if not hass_url:
        logger.error("HOMEASSISTANT_URL not set. Please set it in .env file")
        return False

    if not hass_token:
        logger.error("HOMEASSISTANT_TOKEN not set. Please set it in .env file")
        return False

    logger.info(f"Testing connection to: {hass_url}")

    try:
        # Initialize MCP server
        mcp = HomeAssistantMCP(hass_url=hass_url, hass_token=hass_token)

        # Test basic API call
        logger.info("Testing API connection...")
        states = await mcp.get_states()

        if states:
            logger.info(f"Connection successful! Found {len(states)} entities")
            logger.info("Sample entities:")

            # Show first 5 entities as examples
            for i, state in enumerate(states[:5]):
                entity_id = state.get('entity_id', 'unknown')
                state_value = state.get('state', 'unknown')
                logger.info(f"  {i+1}. {entity_id} ({state_value})")

            return True
        else:
            logger.warning("Connected but no entities found")
            return True

    except Exception as e:
        logger.error(f"Connection failed: {e}")
        logger.info("Troubleshooting:")
        logger.info("1. Check your Home Assistant URL is correct")
        logger.info("2. Verify your long-lived access token is valid")
        logger.info("3. Ensure Home Assistant is running and accessible")
        return False


async def main():
    """Main test function."""
    logger.info("Home Assistant MCP Server Connection Test")
    logger.info("==========================================")

    success = await test_connection()

    if success:
        logger.info("SUCCESS: MCP server is ready!")
        logger.info("Next steps:")
        logger.info("1. Configure VS Code (see README.md)")
        logger.info("2. Try asking: 'What lights are currently on?'")
        logger.info("3. Create automations with natural language")
        return 0
    else:
        logger.error("FAILED: Please fix the issues above and try again")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))