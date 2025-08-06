import time
import os
import functools
import random
import string
from datetime import datetime, timedelta
from typing import Callable, Any, Dict, List, Optional, Union
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from appium.webdriver.webdriver import WebDriver as AppiumWebDriver
from .logger import get_logger, log_screenshot

logger = get_logger(__name__)

# Retry decorator
def retry_on_failure(max_attempts: int = 3, delay: float = 1.0, exceptions: tuple = (Exception,)):
    """
    Retry decorator for functions that might fail
    
    Args:
        max_attempts (int): Maximum number of retry attempts
        delay (float): Delay between attempts in seconds
        exceptions (tuple): Tuple of exceptions to catch and retry
    
    Returns:
        Decorated function
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        logger.warning(f"Attempt {attempt + 1} failed for {func.__name__}: {str(e)}. Retrying in {delay}s...")
                        time.sleep(delay)
                    else:
                        logger.error(f"All {max_attempts} attempts failed for {func.__name__}")
            
            raise last_exception
        return wrapper
    return decorator

# Web element helpers
def wait_for_element(driver: WebDriver, locator: tuple, timeout: int = 10, condition: str = "presence") -> WebElement:
    """
    Wait for element with different conditions
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
        locator (tuple): Element locator (By.ID, "element_id")
        timeout (int): Timeout in seconds
        condition (str): Wait condition (presence, visible, clickable)
    
    Returns:
        WebElement: Found element
    
    Raises:
        TimeoutException: If element not found within timeout
    """
    wait = WebDriverWait(driver, timeout)
    
    conditions = {
        "presence": EC.presence_of_element_located(locator),
        "visible": EC.visibility_of_element_located(locator),
        "clickable": EC.element_to_be_clickable(locator),
        "invisible": EC.invisibility_of_element_located(locator)
    }
    
    if condition not in conditions:
        raise ValueError(f"Invalid condition: {condition}. Available: {list(conditions.keys())}")
    
    try:
        element = wait.until(conditions[condition])
        logger.debug(f"Element found: {locator} with condition: {condition}")
        return element
    except TimeoutException:
        logger.error(f"Element not found: {locator} with condition: {condition} within {timeout}s")
        raise

def wait_for_elements(driver: WebDriver, locator: tuple, timeout: int = 10, min_count: int = 1) -> List[WebElement]:
    """
    Wait for multiple elements
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
        locator (tuple): Element locator
        timeout (int): Timeout in seconds
        min_count (int): Minimum number of elements expected
    
    Returns:
        List[WebElement]: Found elements
    """
    wait = WebDriverWait(driver, timeout)
    
    try:
        elements = wait.until(lambda d: d.find_elements(*locator))
        if len(elements) >= min_count:
            logger.debug(f"Found {len(elements)} elements: {locator}")
            return elements
        else:
            raise TimeoutException(f"Expected at least {min_count} elements, found {len(elements)}")
    except TimeoutException:
        logger.error(f"Elements not found: {locator} within {timeout}s")
        raise

def safe_click(driver: WebDriver, locator: tuple, timeout: int = 10) -> bool:
    """
    Safely click an element with retry logic
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
        locator (tuple): Element locator
        timeout (int): Timeout in seconds
    
    Returns:
        bool: True if click successful, False otherwise
    """
    try:
        element = wait_for_element(driver, locator, timeout, "clickable")
        
        # Scroll element into view
        driver.execute_script("arguments[0].scrollIntoView(true);", element)
        time.sleep(0.5)
        
        # Try regular click first
        try:
            element.click()
            logger.debug(f"Successfully clicked element: {locator}")
            return True
        except Exception:
            # Fallback to JavaScript click
            driver.execute_script("arguments[0].click();", element)
            logger.debug(f"Successfully clicked element using JavaScript: {locator}")
            return True
            
    except Exception as e:
        logger.error(f"Failed to click element {locator}: {str(e)}")
        return False

def safe_send_keys(driver: WebDriver, locator: tuple, text: str, timeout: int = 10, clear_first: bool = True) -> bool:
    """
    Safely send keys to an element
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
        locator (tuple): Element locator
        text (str): Text to send
        timeout (int): Timeout in seconds
        clear_first (bool): Clear field before sending keys
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        element = wait_for_element(driver, locator, timeout, "visible")
        
        if clear_first:
            element.clear()
        
        element.send_keys(text)
        logger.debug(f"Successfully sent keys to element: {locator}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send keys to element {locator}: {str(e)}")
        return False

def get_element_text(driver: WebDriver, locator: tuple, timeout: int = 10) -> Optional[str]:
    """
    Get text from an element
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
        locator (tuple): Element locator
        timeout (int): Timeout in seconds
    
    Returns:
        str: Element text or None if not found
    """
    try:
        element = wait_for_element(driver, locator, timeout, "visible")
        text = element.text.strip()
        logger.debug(f"Got text from element {locator}: {text}")
        return text
    except Exception as e:
        logger.error(f"Failed to get text from element {locator}: {str(e)}")
        return None

def is_element_present(driver: WebDriver, locator: tuple, timeout: int = 5) -> bool:
    """
    Check if element is present
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
        locator (tuple): Element locator
        timeout (int): Timeout in seconds
    
    Returns:
        bool: True if element present, False otherwise
    """
    try:
        wait_for_element(driver, locator, timeout, "presence")
        return True
    except TimeoutException:
        return False

def is_element_visible(driver: WebDriver, locator: tuple, timeout: int = 5) -> bool:
    """
    Check if element is visible
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
        locator (tuple): Element locator
        timeout (int): Timeout in seconds
    
    Returns:
        bool: True if element visible, False otherwise
    """
    try:
        wait_for_element(driver, locator, timeout, "visible")
        return True
    except TimeoutException:
        return False

# Screenshot helpers
def take_screenshot(driver: Union[WebDriver, AppiumWebDriver], name: str = None, directory: str = "reports/screenshots") -> str:
    """
    Take screenshot
    
    Args:
        driver: WebDriver instance
        name (str): Screenshot name
        directory (str): Directory to save screenshot
    
    Returns:
        str: Screenshot file path
    """
    os.makedirs(directory, exist_ok=True)
    
    if name is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name = f"screenshot_{timestamp}"
    
    # Ensure name has .png extension
    if not name.endswith('.png'):
        name += '.png'
    
    screenshot_path = os.path.join(directory, name)
    
    try:
        driver.save_screenshot(screenshot_path)
        log_screenshot(screenshot_path)
        logger.info(f"Screenshot saved: {screenshot_path}")
        return screenshot_path
    except Exception as e:
        logger.error(f"Failed to take screenshot: {str(e)}")
        return None

def take_element_screenshot(driver: WebDriver, locator: tuple, name: str = None, directory: str = "reports/screenshots") -> str:
    """
    Take screenshot of specific element
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
        locator (tuple): Element locator
        name (str): Screenshot name
        directory (str): Directory to save screenshot
    
    Returns:
        str: Screenshot file path
    """
    try:
        element = wait_for_element(driver, locator, 10, "visible")
        
        os.makedirs(directory, exist_ok=True)
        
        if name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name = f"element_screenshot_{timestamp}"
        
        if not name.endswith('.png'):
            name += '.png'
        
        screenshot_path = os.path.join(directory, name)
        element.screenshot(screenshot_path)
        
        log_screenshot(screenshot_path)
        logger.info(f"Element screenshot saved: {screenshot_path}")
        return screenshot_path
        
    except Exception as e:
        logger.error(f"Failed to take element screenshot: {str(e)}")
        return None

# Utility functions
def generate_random_string(length: int = 10, include_digits: bool = True, include_special: bool = False) -> str:
    """
    Generate random string
    
    Args:
        length (int): String length
        include_digits (bool): Include digits
        include_special (bool): Include special characters
    
    Returns:
        str: Random string
    """
    characters = string.ascii_letters
    if include_digits:
        characters += string.digits
    if include_special:
        characters += "!@#$%^&*"
    
    return ''.join(random.choice(characters) for _ in range(length))

def generate_random_email(domain: str = "test.com") -> str:
    """
    Generate random email address
    
    Args:
        domain (str): Email domain
    
    Returns:
        str: Random email address
    """
    username = generate_random_string(8, include_digits=True)
    return f"{username}@{domain}"

def wait_for_page_load(driver: WebDriver, timeout: int = 30) -> bool:
    """
    Wait for page to load completely
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
        timeout (int): Timeout in seconds
    
    Returns:
        bool: True if page loaded, False otherwise
    """
    try:
        WebDriverWait(driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        logger.debug("Page loaded completely")
        return True
    except TimeoutException:
        logger.warning(f"Page did not load completely within {timeout}s")
        return False

def scroll_to_element(driver: WebDriver, locator: tuple) -> bool:
    """
    Scroll to element
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
        locator (tuple): Element locator
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        element = wait_for_element(driver, locator, 10, "presence")
        driver.execute_script("arguments[0].scrollIntoView(true);", element)
        time.sleep(0.5)
        logger.debug(f"Scrolled to element: {locator}")
        return True
    except Exception as e:
        logger.error(f"Failed to scroll to element {locator}: {str(e)}")
        return False

def scroll_to_bottom(driver: WebDriver) -> None:
    """
    Scroll to bottom of page
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
    """
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(1)
    logger.debug("Scrolled to bottom of page")

def scroll_to_top(driver: WebDriver) -> None:
    """
    Scroll to top of page
    
    Args:
        driver (WebDriver): Selenium WebDriver instance
    """
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(1)
    logger.debug("Scrolled to top of page")

# Date and time helpers
def get_current_timestamp() -> str:
    """
    Get current timestamp as string
    
    Returns:
        str: Current timestamp
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_future_date(days: int = 1) -> str:
    """
    Get future date
    
    Args:
        days (int): Number of days in future
    
    Returns:
        str: Future date in YYYY-MM-DD format
    """
    future_date = datetime.now() + timedelta(days=days)
    return future_date.strftime("%Y-%m-%d")

def get_past_date(days: int = 1) -> str:
    """
    Get past date
    
    Args:
        days (int): Number of days in past
    
    Returns:
        str: Past date in YYYY-MM-DD format
    """
    past_date = datetime.now() - timedelta(days=days)
    return past_date.strftime("%Y-%m-%d")

# Mobile helpers
def swipe_up(driver: AppiumWebDriver, duration: int = 1000) -> None:
    """
    Swipe up on mobile device
    
    Args:
        driver (AppiumWebDriver): Appium WebDriver instance
        duration (int): Swipe duration in milliseconds
    """
    size = driver.get_window_size()
    start_x = size['width'] // 2
    start_y = size['height'] * 0.8
    end_y = size['height'] * 0.2
    
    driver.swipe(start_x, start_y, start_x, end_y, duration)
    logger.debug("Swiped up")

def swipe_down(driver: AppiumWebDriver, duration: int = 1000) -> None:
    """
    Swipe down on mobile device
    
    Args:
        driver (AppiumWebDriver): Appium WebDriver instance
        duration (int): Swipe duration in milliseconds
    """
    size = driver.get_window_size()
    start_x = size['width'] // 2
    start_y = size['height'] * 0.2
    end_y = size['height'] * 0.8
    
    driver.swipe(start_x, start_y, start_x, end_y, duration)
    logger.debug("Swiped down")

def swipe_left(driver: AppiumWebDriver, duration: int = 1000) -> None:
    """
    Swipe left on mobile device
    
    Args:
        driver (AppiumWebDriver): Appium WebDriver instance
        duration (int): Swipe duration in milliseconds
    """
    size = driver.get_window_size()
    start_x = size['width'] * 0.8
    start_y = size['height'] // 2
    end_x = size['width'] * 0.2
    
    driver.swipe(start_x, start_y, end_x, start_y, duration)
    logger.debug("Swiped left")

def swipe_right(driver: AppiumWebDriver, duration: int = 1000) -> None:
    """
    Swipe right on mobile device
    
    Args:
        driver (AppiumWebDriver): Appium WebDriver instance
        duration (int): Swipe duration in milliseconds
    """
    size = driver.get_window_size()
    start_x = size['width'] * 0.2
    start_y = size['height'] // 2
    end_x = size['width'] * 0.8
    
    driver.swipe(start_x, start_y, end_x, start_y, duration)
    logger.debug("Swiped right")

# Performance helpers
def measure_execution_time(func: Callable) -> Callable:
    """
    Decorator to measure function execution time
    
    Args:
        func (Callable): Function to measure
    
    Returns:
        Callable: Decorated function
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        logger.info(f"Function {func.__name__} executed in {execution_time:.3f} seconds")
        return result
    return wrapper

def wait_with_timeout(condition: Callable, timeout: int = 10, poll_frequency: float = 0.5) -> bool:
    """
    Wait for condition with timeout
    
    Args:
        condition (Callable): Condition function that returns bool
        timeout (int): Timeout in seconds
        poll_frequency (float): How often to check condition
    
    Returns:
        bool: True if condition met, False if timeout
    """
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        if condition():
            return True
        time.sleep(poll_frequency)
    
    return False