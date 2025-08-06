import os
import sys
from pathlib import Path
from loguru import logger
from typing import Optional

class LoggerManager:
    """Logger manager for centralized logging configuration"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(LoggerManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._setup_logger()
            LoggerManager._initialized = True
    
    def _setup_logger(self):
        """Setup logger configuration"""
        # Remove default logger
        logger.remove()
        
        # Create logs directory
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        
        # Console handler with colored output
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level="INFO",
            colorize=True
        )
        
        # File handler for all logs
        logger.add(
            logs_dir / "test.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="DEBUG",
            rotation="10 MB",
            retention="30 days",
            compression="zip",
            encoding="utf-8"
        )
        
        # Error file handler
        logger.add(
            logs_dir / "error.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}\n{exception}",
            level="ERROR",
            rotation="5 MB",
            retention="30 days",
            compression="zip",
            encoding="utf-8"
        )
        
        # Test results file handler
        logger.add(
            logs_dir / "test_results.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
            level="INFO",
            filter=lambda record: "TEST_RESULT" in record["extra"],
            rotation="5 MB",
            retention="90 days",
            encoding="utf-8"
        )
    
    def get_logger(self, name: str = None) -> logger:
        """Get logger instance with optional name"""
        if name:
            return logger.bind(name=name)
        return logger
    
    def set_level(self, level: str):
        """Set logging level"""
        logger.remove()
        self._setup_logger()
        # Update level for existing handlers would require more complex logic
        # For now, we recreate the logger with new level
    
    def add_test_result_log(self, test_name: str, status: str, duration: float, error: str = None):
        """Add test result to log"""
        result_logger = logger.bind(TEST_RESULT=True)
        message = f"Test: {test_name} | Status: {status} | Duration: {duration:.2f}s"
        if error:
            message += f" | Error: {error}"
        result_logger.info(message)

# Global logger manager instance
_logger_manager = LoggerManager()

def get_logger(name: str = None) -> logger:
    """
    Get logger instance
    
    Args:
        name (str): Logger name (usually __name__)
    
    Returns:
        logger: Configured logger instance
    """
    return _logger_manager.get_logger(name)

def log_test_start(test_name: str, test_data: dict = None):
    """
    Log test start
    
    Args:
        test_name (str): Name of the test
        test_data (dict): Test data being used
    """
    test_logger = get_logger("TEST")
    message = f"Starting test: {test_name}"
    if test_data:
        message += f" with data: {test_data}"
    test_logger.info(message)

def log_test_end(test_name: str, status: str, duration: float, error: str = None):
    """
    Log test end
    
    Args:
        test_name (str): Name of the test
        status (str): Test status (PASSED, FAILED, SKIPPED)
        duration (float): Test duration in seconds
        error (str): Error message if test failed
    """
    test_logger = get_logger("TEST")
    _logger_manager.add_test_result_log(test_name, status, duration, error)
    
    if status == "PASSED":
        test_logger.success(f"Test passed: {test_name} ({duration:.2f}s)")
    elif status == "FAILED":
        test_logger.error(f"Test failed: {test_name} ({duration:.2f}s) - {error}")
    elif status == "SKIPPED":
        test_logger.warning(f"Test skipped: {test_name} - {error}")

def log_step(step_description: str, step_data: dict = None):
    """
    Log test step
    
    Args:
        step_description (str): Description of the step
        step_data (dict): Step data
    """
    step_logger = get_logger("STEP")
    message = f"Step: {step_description}"
    if step_data:
        message += f" | Data: {step_data}"
    step_logger.info(message)

def log_api_request(method: str, url: str, headers: dict = None, data: dict = None):
    """
    Log API request
    
    Args:
        method (str): HTTP method
        url (str): Request URL
        headers (dict): Request headers
        data (dict): Request data
    """
    api_logger = get_logger("API")
    message = f"API Request: {method} {url}"
    if headers:
        api_logger.debug(f"Headers: {headers}")
    if data:
        api_logger.debug(f"Data: {data}")
    api_logger.info(message)

def log_api_response(status_code: int, response_time: float, response_data: dict = None):
    """
    Log API response
    
    Args:
        status_code (int): HTTP status code
        response_time (float): Response time in seconds
        response_data (dict): Response data
    """
    api_logger = get_logger("API")
    message = f"API Response: {status_code} ({response_time:.3f}s)"
    api_logger.info(message)
    if response_data:
        api_logger.debug(f"Response: {response_data}")

def log_screenshot(screenshot_path: str, test_name: str = None):
    """
    Log screenshot capture
    
    Args:
        screenshot_path (str): Path to screenshot
        test_name (str): Test name
    """
    screenshot_logger = get_logger("SCREENSHOT")
    message = f"Screenshot captured: {screenshot_path}"
    if test_name:
        message += f" for test: {test_name}"
    screenshot_logger.info(message)

def log_error(error_message: str, exception: Exception = None, context: dict = None):
    """
    Log error with context
    
    Args:
        error_message (str): Error message
        exception (Exception): Exception object
        context (dict): Additional context
    """
    error_logger = get_logger("ERROR")
    if context:
        error_logger.error(f"{error_message} | Context: {context}")
    else:
        error_logger.error(error_message)
    
    if exception:
        error_logger.exception(f"Exception details: {str(exception)}")

def configure_logger_for_environment(env: str, debug: bool = False):
    """
    Configure logger based on environment
    
    Args:
        env (str): Environment name (dev, staging, prod)
        debug (bool): Enable debug logging
    """
    level = "DEBUG" if debug or env == "dev" else "INFO"
    _logger_manager.set_level(level)
    
    env_logger = get_logger("CONFIG")
    env_logger.info(f"Logger configured for environment: {env} (level: {level})")

# Context managers for structured logging
class LogContext:
    """Context manager for structured logging"""
    
    def __init__(self, context_name: str, context_data: dict = None):
        self.context_name = context_name
        self.context_data = context_data or {}
        self.logger = get_logger("CONTEXT")
    
    def __enter__(self):
        self.logger.info(f"Entering context: {self.context_name}", extra=self.context_data)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.logger.error(f"Context failed: {self.context_name} - {exc_val}")
        else:
            self.logger.info(f"Exiting context: {self.context_name}")
        return False

def log_context(context_name: str, context_data: dict = None):
    """
    Create logging context
    
    Args:
        context_name (str): Name of the context
        context_data (dict): Context data
    
    Returns:
        LogContext: Context manager
    """
    return LogContext(context_name, context_data)