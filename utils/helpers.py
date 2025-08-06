import os
from datetime import datetime
from typing import Union
from selenium.webdriver.remote.webdriver import WebDriver
from appium.webdriver.webdriver import WebDriver as AppiumWebDriver
from .logger import get_logger, log_screenshot

logger = get_logger(__name__)

# Screenshot helpers - keeping these as they are used across multiple modules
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
        from .web_helpers import WebElementHelper
        element_helper = WebElementHelper(driver)
        element = element_helper.wait_for_element(locator, 10, "visible")
        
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