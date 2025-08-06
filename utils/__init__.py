"""Utilities package for QA Framework"""

__version__ = "1.0.0"
__author__ = "QA Team"

# Import commonly used utilities
from .config_manager import ConfigManager
from .logger import get_logger
from .data_loader import DataLoader
from .helpers import *

__all__ = [
    'ConfigManager',
    'get_logger',
    'DataLoader',
    'wait_for_element',
    'take_screenshot',
    'generate_test_data',
    'retry_on_failure'
]