#!/usr/bin/env python3
"""
Home Assistant MCP Server Health Check
Monitors the health and performance of the MCP server.
"""

import os
import sys
import asyncio
import time
import psutil
from pathlib import Path
from typing import Dict, Any

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

try:
    from config_validator import ConfigValidator
    from logging_config import get_logger, setup_logging
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)


class HealthChecker:
    """Health checker for Home Assistant MCP server."""

    def __init__(self):
        setup_logging()
        self.logger = get_logger(__name__)
        self.validator = ConfigValidator()

    async def check_home_assistant_connectivity(self) -> Dict[str, Any]:
        """Check Home Assistant connectivity."""
        import aiohttp

        start_time = time.time()
        result = {
            'status': 'unknown',
            'response_time': None,
            'error': None
        }

        url = os.getenv('HOMEASSISTANT_URL')
        token = os.getenv('HOMEASSISTANT_TOKEN')

        if not url or not token:
            result['status'] = 'error'
            result['error'] = 'Missing HOMEASSISTANT_URL or HOMEASSISTANT_TOKEN'
            return result

        try:
            headers = {'Authorization': f'Bearer {token}'}
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{url}/api/", headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    result['response_time'] = time.time() - start_time
                    if response.status == 200:
                        result['status'] = 'healthy'
                    elif response.status == 401:
                        result['status'] = 'auth_error'
                        result['error'] = 'Invalid authentication token'
                    else:
                        result['status'] = 'error'
                        result['error'] = f'HTTP {response.status}'
        except asyncio.TimeoutError:
            result['status'] = 'timeout'
            result['error'] = 'Connection timeout'
        except Exception as e:
            result['status'] = 'error'
            result['error'] = str(e)

        return result

    def check_system_resources(self) -> Dict[str, Any]:
        """Check system resource usage."""
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent,
            'process_count': len(psutil.pids())
        }

    def check_configuration(self) -> Dict[str, Any]:
        """Check configuration validity."""
        success, errors, warnings = self.validator.validate_all()

        return {
            'valid': success,
            'errors': errors,
            'warnings': warnings
        }

    def check_environment(self) -> Dict[str, Any]:
        """Check environment setup."""
        required_vars = ['HOMEASSISTANT_URL', 'HOMEASSISTANT_TOKEN']
        optional_vars = ['LOG_LEVEL', 'MCP_SERVER_NAME']

        present_required = all(os.getenv(var) for var in required_vars)
        present_optional = {var: bool(os.getenv(var)) for var in optional_vars}

        return {
            'required_vars_present': present_required,
            'optional_vars_present': present_optional,
            'python_version': sys.version,
            'working_directory': str(Path.cwd())
        }

    async def run_all_checks(self) -> Dict[str, Any]:
        """Run all health checks."""
        self.logger.info("Running health checks...")

        results = {
            'timestamp': time.time(),
            'checks': {
                'configuration': self.check_configuration(),
                'environment': self.check_environment(),
                'system_resources': self.check_system_resources(),
                'home_assistant': await self.check_home_assistant_connectivity()
            }
        }

        # Calculate overall health
        checks = results['checks']
        overall_healthy = (
            checks['configuration']['valid'] and
            checks['environment']['required_vars_present'] and
            checks['home_assistant']['status'] == 'healthy'
        )

        results['overall_healthy'] = overall_healthy
        results['overall_status'] = 'healthy' if overall_healthy else 'unhealthy'

        return results

    def format_results(self, results: Dict[str, Any]) -> str:
        """Format health check results for display."""
        lines = []
        lines.append("🏥 Home Assistant MCP Server Health Check")
        lines.append("=" * 45)
        lines.append(f"Status: {'✅ HEALTHY' if results['overall_healthy'] else '❌ UNHEALTHY'}")
        lines.append(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(results['timestamp']))}")
        lines.append("")

        # Configuration
        config = results['checks']['configuration']
        lines.append("📋 Configuration:")
        lines.append(f"  Valid: {'✅' if config['valid'] else '❌'}")
        if config['errors']:
            lines.append("  Errors:")
            for error in config['errors']:
                lines.append(f"    • {error}")
        if config['warnings']:
            lines.append("  Warnings:")
            for warning in config['warnings']:
                lines.append(f"    • {warning}")
        lines.append("")

        # Environment
        env = results['checks']['environment']
        lines.append("🌍 Environment:")
        lines.append(f"  Required vars: {'✅' if env['required_vars_present'] else '❌'}")
        lines.append(f"  Python: {env['python_version'].split()[0]}")
        lines.append("")

        # Home Assistant
        ha = results['checks']['home_assistant']
        lines.append("🏠 Home Assistant:")
        status_emoji = {
            'healthy': '✅',
            'auth_error': '🔐',
            'timeout': '⏱️',
            'error': '❌',
            'unknown': '❓'
        }.get(ha['status'], '❓')
        lines.append(f"  Status: {status_emoji} {ha['status']}")
        if ha['response_time']:
            lines.append(f"  Response time: {ha['response_time']:.2f}s")
        if ha['error']:
            lines.append(f"  Error: {ha['error']}")
        lines.append("")

        # System Resources
        sys_res = results['checks']['system_resources']
        lines.append("💻 System Resources:")
        lines.append(f"  CPU: {sys_res['cpu_percent']:.1f}%")
        lines.append(f"  Memory: {sys_res['memory_percent']:.1f}%")
        lines.append(f"  Disk: {sys_res['disk_usage']:.1f}%")

        return "\n".join(lines)


async def main():
    """Main health check function."""
    checker = HealthChecker()

    try:
        results = await checker.run_all_checks()
        print(checker.format_results(results))

        # Exit with appropriate code
        sys.exit(0 if results['overall_healthy'] else 1)

    except Exception as e:
        checker.logger.error(f"Health check failed: {e}")
        print(f"❌ Health check failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())