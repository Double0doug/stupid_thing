#!/usr/bin/env python3
"""
Home Assistant MCP Server Configuration Validator
Validates environment variables and configuration before startup.
"""

import os
import re
import sys
from urllib.parse import urlparse
from typing import List, Tuple


class ConfigValidator:
    """Validates Home Assistant MCP server configuration."""

    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def validate_url(self, url: str) -> bool:
        """Validate Home Assistant URL format."""
        if not url:
            return False

        try:
            parsed = urlparse(url)
            # Must have scheme and netloc
            if not parsed.scheme or not parsed.netloc:
                return False
            # Must be http or https
            if parsed.scheme not in ['http', 'https']:
                return False
            return True
        except Exception:
            return False

    def validate_token(self, token: str) -> bool:
        """Validate Home Assistant token format."""
        if not token:
            return False
        # Basic validation - should be reasonably long and not contain suspicious chars
        if len(token) < 20:
            return False
        # Should not contain spaces or common placeholder text
        if any(char in token.lower() for char in [' ', 'your', 'token', 'here', 'example']):
            return False
        return True

    def validate_log_level(self, level: str) -> bool:
        """Validate logging level."""
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        return level.upper() in valid_levels

    def validate_required_vars(self) -> bool:
        """Validate all required environment variables."""
        required_vars = {
            'HOMEASSISTANT_URL': self.validate_url,
            'HOMEASSISTANT_TOKEN': self.validate_token
        }

        all_valid = True

        for var_name, validator in required_vars.items():
            value = os.getenv(var_name)
            if not value:
                self.errors.append(f"Missing required environment variable: {var_name}")
                all_valid = False
            elif not validator(value):
                self.errors.append(f"Invalid value for {var_name}")
                all_valid = False

        return all_valid

    def validate_optional_vars(self):
        """Validate optional environment variables."""
        # Validate LOG_LEVEL
        log_level = os.getenv('LOG_LEVEL', 'INFO')
        if not self.validate_log_level(log_level):
            self.warnings.append(f"Invalid LOG_LEVEL '{log_level}', using INFO")

        # Validate numeric variables
        numeric_vars = {
            'RATE_LIMIT': (1, 1000),
            'API_TIMEOUT': (1, 300)
        }

        for var_name, (min_val, max_val) in numeric_vars.items():
            value = os.getenv(var_name)
            if value:
                try:
                    num_value = int(value)
                    if not (min_val <= num_value <= max_val):
                        self.warnings.append(f"{var_name} should be between {min_val} and {max_val}")
                except ValueError:
                    self.warnings.append(f"{var_name} must be a valid integer")

    def validate_network_connectivity(self) -> bool:
        """Test basic network connectivity to Home Assistant."""
        import asyncio
        import aiohttp

        async def test_connection():
            url = os.getenv('HOMEASSISTANT_URL')
            if not url:
                return False

            # Remove trailing slash if present
            if url.endswith('/'):
                url = url.rstrip('/')

            # Test basic connectivity
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(f"{url}/api/", timeout=aiohttp.ClientTimeout(total=10)) as response:
                        return response.status in [200, 401]  # 401 is OK (just need auth)
            except Exception as e:
                self.warnings.append(f"Cannot connect to Home Assistant: {e}")
                return False

        try:
            return asyncio.run(test_connection())
        except Exception as e:
            self.errors.append(f"Network test failed: {e}")
            return False

    def validate_all(self) -> Tuple[bool, List[str], List[str]]:
        """Run all validation checks."""
        # Clear previous results
        self.errors.clear()
        self.warnings.clear()

        # Validate required variables
        required_ok = self.validate_required_vars()

        # Validate optional variables
        self.validate_optional_vars()

        # Test connectivity if required vars are OK
        connectivity_ok = False
        if required_ok:
            connectivity_ok = self.validate_network_connectivity()

        # Overall success
        success = required_ok and connectivity_ok

        return success, self.errors.copy(), self.warnings.copy()


def main():
    """Main validation function."""
    print("🔍 Validating Home Assistant MCP Server Configuration")
    print("=" * 55)

    validator = ConfigValidator()
    success, errors, warnings = validator.validate_all()

    if errors:
        print("\n❌ ERRORS:")
        for error in errors:
            print(f"  • {error}")

    if warnings:
        print("\n⚠️  WARNINGS:")
        for warning in warnings:
            print(f"  • {warning}")

    if success:
        print("\n✅ Configuration validation PASSED")
        print("🎉 MCP server is ready to run!")
        return 0
    else:
        print("\n❌ Configuration validation FAILED")
        print("🔧 Please fix the errors above before running the MCP server")
        return 1


if __name__ == "__main__":
    sys.exit(main())