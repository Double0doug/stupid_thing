#!/usr/bin/env python3
"""
Home Assistant MCP Server Logging Configuration
Provides centralized logging configuration for all components.
"""

import os
import logging
import logging.config
from pathlib import Path


def get_log_level() -> int:
    """Get logging level from environment variable."""
    level_map = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL
    }

    level_name = os.getenv('LOG_LEVEL', 'INFO').upper()
    return level_map.get(level_name, logging.INFO)


def get_log_file_path() -> Path:
    """Get log file path."""
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    return log_dir / 'ha_mcp_server.log'


LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'detailed': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S'
        },
        'simple': {
            'format': '%(levelname)s - %(message)s'
        },
        'json': {
            'format': '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}',
            'datefmt': '%Y-%m-%dT%H:%M:%S%z'
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
            'level': get_log_level(),
            'stream': 'ext://sys.stdout'
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'formatter': 'detailed',
            'level': logging.DEBUG,
            'filename': str(get_log_file_path()),
            'maxBytes': 10 * 1024 * 1024,  # 10MB
            'backupCount': 5
        }
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': get_log_level()
    },
    'loggers': {
        'homeassistant_mcp': {
            'handlers': ['console', 'file'],
            'level': get_log_level(),
            'propagate': False
        },
        'aiohttp': {
            'handlers': ['file'],
            'level': logging.WARNING,
            'propagate': False
        },
        'urllib3': {
            'handlers': ['file'],
            'level': logging.WARNING,
            'propagate': False
        }
    }
}


def setup_logging():
    """Setup logging configuration."""
    logging.config.dictConfig(LOGGING_CONFIG)

    # Log startup information
    logger = logging.getLogger(__name__)
    logger.info("Logging configured")
    logger.info(f"Log level: {logging.getLevelName(get_log_level())}")
    logger.info(f"Log file: {get_log_file_path()}")


def get_logger(name: str) -> logging.Logger:
    """Get a configured logger instance."""
    return logging.getLogger(name)


if __name__ == "__main__":
    # Test logging configuration
    setup_logging()
    logger = get_logger(__name__)
    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    print(f"Logs written to: {get_log_file_path()}")