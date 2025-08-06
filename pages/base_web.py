from abc import ABC, abstractmethod
from typing import Optional, List, Tuple, Any
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from utils.logger import get_logger, log_step
from utils.helpers import (
    wait_for_element, wait_for_elements, safe_click, safe_send_keys,
    take_screenshot, scroll_to_element, wait_for_page_load
)

class BasePage(ABC):
    """Base page class for all web pages using Page Object Model"""
    
    def __init__(self, driver: WebDriver, base_url: str = ""):
        """
        Initialize base page
        
        Args:
            driver (WebDriver): Selenium WebDriver instance
            base_url (str): Base URL for the application
        """
        self.driver = driver
        self.base_url = base_url
        self.logger = get_logger(self.__class__.__name__)
        self.wait = WebDriverWait(driver, 10)
        self.actions = ActionChains(driver)
        
        # Common locators that might be used across pages
        self.LOADING_SPINNER = (By.CSS_SELECTOR, ".loading, .spinner, [data-testid='loading']")
        self.ERROR_MESSAGE = (By.CSS_SELECTOR, ".error, .alert-danger, [data-testid='error']")
        self.SUCCESS_MESSAGE = (By.CSS_SELECTOR, ".success, .alert-success, [data-testid='success']")
    
    @property
    @abstractmethod
    def page_title(self) -> str:
        """Expected page title - must be implemented by subclasses"""
        pass
    
    @property
    @abstractmethod
    def page_url(self) -> str:
        """Page URL path - must be implemented by subclasses"""
        pass
    
    def navigate_to(self, url: str = None) -> 'BasePage':
        """
        Navigate to page
        
        Args:
            url (str): URL to navigate to. If None, uses page_url
        
        Returns:
            BasePage: Self for method chaining
        """
        target_url = url or f"{self.base_url}{self.page_url}"
        log_step(f"Navigating to: {target_url}")
        
        self.driver.get(target_url)
        self.wait_for_page_load()
        
        self.logger.info(f"Navigated to: {target_url}")
        return self
    
    def wait_for_page_load(self, timeout: int = 30) -> bool:
        """
        Wait for page to load completely
        
        Args:
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if page loaded successfully
        """
        return wait_for_page_load(self.driver, timeout)
    
    def is_page_loaded(self) -> bool:
        """
        Check if page is loaded by verifying title
        
        Returns:
            bool: True if page is loaded
        """
        try:
            current_title = self.driver.title
            expected_title = self.page_title
            
            if expected_title in current_title:
                self.logger.debug(f"Page loaded successfully: {current_title}")
                return True
            else:
                self.logger.warning(f"Page title mismatch. Expected: {expected_title}, Got: {current_title}")
                return False
        except Exception as e:
            self.logger.error(f"Error checking page load: {str(e)}")
            return False
    
    def wait_for_element(self, locator: Tuple[str, str], timeout: int = 10, condition: str = "presence") -> WebElement:
        """
        Wait for element with specified condition
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
            condition (str): Wait condition
        
        Returns:
            WebElement: Found element
        """
        return wait_for_element(self.driver, locator, timeout, condition)
    
    def wait_for_elements(self, locator: Tuple[str, str], timeout: int = 10, min_count: int = 1) -> List[WebElement]:
        """
        Wait for multiple elements
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
            min_count (int): Minimum expected count
        
        Returns:
            List[WebElement]: Found elements
        """
        return wait_for_elements(self.driver, locator, timeout, min_count)
    
    def click_element(self, locator: Tuple[str, str], timeout: int = 10) -> bool:
        """
        Click an element safely
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if click successful
        """
        log_step(f"Clicking element: {locator}")
        return safe_click(self.driver, locator, timeout)
    
    def send_keys_to_element(self, locator: Tuple[str, str], text: str, timeout: int = 10, clear_first: bool = True) -> bool:
        """
        Send keys to an element
        
        Args:
            locator (Tuple): Element locator
            text (str): Text to send
            timeout (int): Timeout in seconds
            clear_first (bool): Clear field before typing
        
        Returns:
            bool: True if successful
        """
        log_step(f"Sending keys to element: {locator}", {"text": text})
        return safe_send_keys(self.driver, locator, text, timeout, clear_first)
    
    def get_element_text(self, locator: Tuple[str, str], timeout: int = 10) -> Optional[str]:
        """
        Get text from an element
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
        
        Returns:
            str: Element text or None
        """
        try:
            element = self.wait_for_element(locator, timeout, "visible")
            text = element.text.strip()
            self.logger.debug(f"Got text from {locator}: {text}")
            return text
        except Exception as e:
            self.logger.error(f"Failed to get text from {locator}: {str(e)}")
            return None
    
    def get_element_attribute(self, locator: Tuple[str, str], attribute: str, timeout: int = 10) -> Optional[str]:
        """
        Get attribute value from an element
        
        Args:
            locator (Tuple): Element locator
            attribute (str): Attribute name
            timeout (int): Timeout in seconds
        
        Returns:
            str: Attribute value or None
        """
        try:
            element = self.wait_for_element(locator, timeout, "presence")
            value = element.get_attribute(attribute)
            self.logger.debug(f"Got attribute {attribute} from {locator}: {value}")
            return value
        except Exception as e:
            self.logger.error(f"Failed to get attribute {attribute} from {locator}: {str(e)}")
            return None
    
    def is_element_present(self, locator: Tuple[str, str], timeout: int = 5) -> bool:
        """
        Check if element is present
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if element present
        """
        try:
            self.wait_for_element(locator, timeout, "presence")
            return True
        except TimeoutException:
            return False
    
    def is_element_visible(self, locator: Tuple[str, str], timeout: int = 5) -> bool:
        """
        Check if element is visible
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if element visible
        """
        try:
            self.wait_for_element(locator, timeout, "visible")
            return True
        except TimeoutException:
            return False
    
    def wait_for_element_to_disappear(self, locator: Tuple[str, str], timeout: int = 10) -> bool:
        """
        Wait for element to disappear
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if element disappeared
        """
        try:
            self.wait_for_element(locator, timeout, "invisible")
            return True
        except TimeoutException:
            return False
    
    def select_dropdown_by_text(self, locator: Tuple[str, str], text: str, timeout: int = 10) -> bool:
        """
        Select dropdown option by visible text
        
        Args:
            locator (Tuple): Dropdown locator
            text (str): Option text
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if selection successful
        """
        try:
            element = self.wait_for_element(locator, timeout, "clickable")
            select = Select(element)
            select.select_by_visible_text(text)
            log_step(f"Selected dropdown option: {text}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to select dropdown option {text}: {str(e)}")
            return False
    
    def select_dropdown_by_value(self, locator: Tuple[str, str], value: str, timeout: int = 10) -> bool:
        """
        Select dropdown option by value
        
        Args:
            locator (Tuple): Dropdown locator
            value (str): Option value
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if selection successful
        """
        try:
            element = self.wait_for_element(locator, timeout, "clickable")
            select = Select(element)
            select.select_by_value(value)
            log_step(f"Selected dropdown value: {value}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to select dropdown value {value}: {str(e)}")
            return False
    
    def hover_over_element(self, locator: Tuple[str, str], timeout: int = 10) -> bool:
        """
        Hover over an element
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if hover successful
        """
        try:
            element = self.wait_for_element(locator, timeout, "visible")
            self.actions.move_to_element(element).perform()
            log_step(f"Hovered over element: {locator}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to hover over element {locator}: {str(e)}")
            return False
    
    def double_click_element(self, locator: Tuple[str, str], timeout: int = 10) -> bool:
        """
        Double click an element
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if double click successful
        """
        try:
            element = self.wait_for_element(locator, timeout, "clickable")
            self.actions.double_click(element).perform()
            log_step(f"Double clicked element: {locator}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to double click element {locator}: {str(e)}")
            return False
    
    def right_click_element(self, locator: Tuple[str, str], timeout: int = 10) -> bool:
        """
        Right click an element
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if right click successful
        """
        try:
            element = self.wait_for_element(locator, timeout, "clickable")
            self.actions.context_click(element).perform()
            log_step(f"Right clicked element: {locator}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to right click element {locator}: {str(e)}")
            return False
    
    def scroll_to_element(self, locator: Tuple[str, str]) -> bool:
        """
        Scroll to an element
        
        Args:
            locator (Tuple): Element locator
        
        Returns:
            bool: True if scroll successful
        """
        return scroll_to_element(self.driver, locator)
    
    def take_screenshot(self, name: str = None) -> str:
        """
        Take screenshot of current page
        
        Args:
            name (str): Screenshot name
        
        Returns:
            str: Screenshot file path
        """
        if name is None:
            name = f"{self.__class__.__name__}_screenshot"
        
        return take_screenshot(self.driver, name)
    
    def refresh_page(self) -> 'BasePage':
        """
        Refresh the current page
        
        Returns:
            BasePage: Self for method chaining
        """
        log_step("Refreshing page")
        self.driver.refresh()
        self.wait_for_page_load()
        return self
    
    def go_back(self) -> 'BasePage':
        """
        Go back to previous page
        
        Returns:
            BasePage: Self for method chaining
        """
        log_step("Going back to previous page")
        self.driver.back()
        self.wait_for_page_load()
        return self
    
    def go_forward(self) -> 'BasePage':
        """
        Go forward to next page
        
        Returns:
            BasePage: Self for method chaining
        """
        log_step("Going forward to next page")
        self.driver.forward()
        self.wait_for_page_load()
        return self
    
    def switch_to_window(self, window_handle: str) -> 'BasePage':
        """
        Switch to specific window
        
        Args:
            window_handle (str): Window handle
        
        Returns:
            BasePage: Self for method chaining
        """
        log_step(f"Switching to window: {window_handle}")
        self.driver.switch_to.window(window_handle)
        return self
    
    def switch_to_new_window(self) -> 'BasePage':
        """
        Switch to the newest window
        
        Returns:
            BasePage: Self for method chaining
        """
        windows = self.driver.window_handles
        if len(windows) > 1:
            self.driver.switch_to.window(windows[-1])
            log_step("Switched to new window")
        return self
    
    def close_current_window(self) -> 'BasePage':
        """
        Close current window and switch to previous
        
        Returns:
            BasePage: Self for method chaining
        """
        windows = self.driver.window_handles
        if len(windows) > 1:
            self.driver.close()
            self.driver.switch_to.window(windows[0])
            log_step("Closed current window")
        return self
    
    def execute_javascript(self, script: str, *args) -> Any:
        """
        Execute JavaScript code
        
        Args:
            script (str): JavaScript code
            *args: Arguments to pass to script
        
        Returns:
            Any: Script return value
        """
        try:
            result = self.driver.execute_script(script, *args)
            self.logger.debug(f"Executed JavaScript: {script}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to execute JavaScript: {str(e)}")
            return None
    
    def wait_for_loading_to_complete(self, timeout: int = 30) -> bool:
        """
        Wait for loading spinner to disappear
        
        Args:
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if loading completed
        """
        try:
            # Wait for loading spinner to appear (optional)
            try:
                self.wait_for_element(self.LOADING_SPINNER, 2, "visible")
            except TimeoutException:
                pass  # Loading spinner might not appear
            
            # Wait for loading spinner to disappear
            return self.wait_for_element_to_disappear(self.LOADING_SPINNER, timeout)
        except Exception as e:
            self.logger.warning(f"Error waiting for loading to complete: {str(e)}")
            return True  # Assume loading completed if we can't detect spinner
    
    def get_current_url(self) -> str:
        """
        Get current page URL
        
        Returns:
            str: Current URL
        """
        return self.driver.current_url
    
    def get_page_title(self) -> str:
        """
        Get current page title
        
        Returns:
            str: Page title
        """
        return self.driver.title
    
    def get_page_source(self) -> str:
        """
        Get page source
        
        Returns:
            str: Page source HTML
        """
        return self.driver.page_source
    
    def press_key(self, key: str) -> 'BasePage':
        """
        Press a key
        
        Args:
            key (str): Key to press (from Keys class)
        
        Returns:
            BasePage: Self for method chaining
        """
        self.actions.send_keys(getattr(Keys, key.upper())).perform()
        log_step(f"Pressed key: {key}")
        return self
    
    def __str__(self) -> str:
        """String representation of the page"""
        return f"{self.__class__.__name__}(url={self.get_current_url()})"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return f"{self.__class__.__name__}(title='{self.page_title}', url='{self.page_url}')"