from abc import ABC, abstractmethod
from typing import Optional, List, Tuple, Dict, Any
from appium.webdriver.webdriver import WebDriver as AppiumWebDriver
from appium.webdriver.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from appium.webdriver.common.touch_action import TouchAction
from appium.webdriver.common.multi_action import MultiAction
from utils.logger import get_logger, log_step
from utils.mobile_helpers import MobileElementHelper, MobileGestureHelper
from utils.helpers import take_screenshot

class BaseMobilePage(ABC):
    """Base mobile page class for all mobile pages using Page Object Model"""
    
    def __init__(self, driver: AppiumWebDriver):
        """
        Initialize base mobile page
        
        Args:
            driver (AppiumWebDriver): Appium WebDriver instance
        """
        self.driver = driver
        self.logger = get_logger(self.__class__.__name__)
        self.wait = WebDriverWait(driver, 10)
        self.touch_action = TouchAction(driver)
        self.element_helper = MobileElementHelper(driver)
        self.gesture_helper = MobileGestureHelper(driver)
        
        # Get device dimensions with error handling
        try:
            self.screen_size = driver.get_window_size()
            self.screen_width = self.screen_size['width']
            self.screen_height = self.screen_size['height']
        except Exception as e:
            self.logger.warning(f"Failed to get window size: {str(e)}, using default values")
            # Use default screen dimensions if get_window_size fails
            self.screen_size = {'width': 1080, 'height': 1920}
            self.screen_width = 1080
            self.screen_height = 1920
        
        # Common mobile locators
        self.LOADING_INDICATOR = (By.ID, "loading")
        self.BACK_BUTTON = (By.ID, "back_button")
        self.MENU_BUTTON = (By.ID, "menu_button")
    
    @property
    @abstractmethod
    def page_identifier(self) -> Tuple[str, str]:
        """Unique identifier for the page - must be implemented by subclasses"""
        pass
    
    def wait_for_element(self, locator: Tuple[str, str], timeout: int = 10, condition: str = "presence") -> WebElement:
        """
        Wait for element with specified condition
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
            condition (str): Wait condition (presence, visible, clickable)
        
        Returns:
            WebElement: Found element
        """
        wait = WebDriverWait(self.driver, timeout)
        
        conditions = {
            "presence": EC.presence_of_element_located(locator),
            "visible": EC.visibility_of_element_located(locator),
            "clickable": EC.element_to_be_clickable(locator)
        }
        
        if condition not in conditions:
            raise ValueError(f"Invalid condition: {condition}")
        
        try:
            element = wait.until(conditions[condition])
            self.logger.debug(f"Element found: {locator} with condition: {condition}")
            return element
        except TimeoutException:
            self.logger.error(f"Element not found: {locator} with condition: {condition} within {timeout}s")
            raise
    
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
        wait = WebDriverWait(self.driver, timeout)
        
        try:
            elements = wait.until(lambda d: d.find_elements(*locator))
            if len(elements) >= min_count:
                self.logger.debug(f"Found {len(elements)} elements: {locator}")
                return elements
            else:
                raise TimeoutException(f"Expected at least {min_count} elements, found {len(elements)}")
        except TimeoutException:
            self.logger.error(f"Elements not found: {locator} within {timeout}s")
            raise
    
    def tap_element(self, locator: Tuple[str, str], timeout: int = 10) -> bool:
        """
        Tap an element
        
        Args:
            locator (Tuple): Element locator
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if tap successful
        """
        try:
            element = self.wait_for_element(locator, timeout, "clickable")
            element.click()
            log_step(f"Tapped element: {locator}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to tap element {locator}: {str(e)}")
            return False
    
    def tap_coordinates(self, x: int, y: int) -> bool:
        """
        Tap at specific coordinates
        
        Args:
            x (int): X coordinate
            y (int): Y coordinate
        
        Returns:
            bool: True if tap successful
        """
        try:
            self.touch_action.tap(x=x, y=y).perform()
            log_step(f"Tapped coordinates: ({x}, {y})")
            return True
        except Exception as e:
            self.logger.error(f"Failed to tap coordinates ({x}, {y}): {str(e)}")
            return False
    
    def long_press_element(self, locator: Tuple[str, str], duration: int = 1000, timeout: int = 10) -> bool:
        """
        Long press an element
        
        Args:
            locator (Tuple): Element locator
            duration (int): Press duration in milliseconds
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if long press successful
        """
        try:
            element = self.wait_for_element(locator, timeout, "visible")
            self.touch_action.long_press(element, duration=duration).perform()
            log_step(f"Long pressed element: {locator} for {duration}ms")
            return True
        except Exception as e:
            self.logger.error(f"Failed to long press element {locator}: {str(e)}")
            return False
    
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
        try:
            element = self.wait_for_element(locator, timeout, "visible")
            
            if clear_first:
                element.clear()
            
            element.send_keys(text)
            log_step(f"Sent keys to element: {locator}", {"text": text})
            return True
        except Exception as e:
            self.logger.error(f"Failed to send keys to element {locator}: {str(e)}")
            return False
    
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
    
    def swipe_up(self, duration: int = 1000) -> bool:
        """
        Swipe up on the screen
        
        Args:
            duration (int): Swipe duration in milliseconds
        
        Returns:
            bool: True if swipe successful
        """
        try:
            self.gesture_helper.swipe_up(duration)
            return True
        except Exception as e:
            self.logger.error(f"Failed to swipe up: {str(e)}")
            return False
    
    def swipe_down(self, duration: int = 1000) -> bool:
        """
        Swipe down on the screen
        
        Args:
            duration (int): Swipe duration in milliseconds
        
        Returns:
            bool: True if swipe successful
        """
        try:
            self.gesture_helper.swipe_down(duration)
            return True
        except Exception as e:
            self.logger.error(f"Failed to swipe down: {str(e)}")
            return False
    
    def swipe_left(self, duration: int = 1000) -> bool:
        """
        Swipe left on the screen
        
        Args:
            duration (int): Swipe duration in milliseconds
        
        Returns:
            bool: True if swipe successful
        """
        try:
            self.gesture_helper.swipe_left(duration)
            return True
        except Exception as e:
            self.logger.error(f"Failed to swipe left: {str(e)}")
            return False
    
    def swipe_right(self, duration: int = 1000) -> bool:
        """
        Swipe right on the screen
        
        Args:
            duration (int): Swipe duration in milliseconds
        
        Returns:
            bool: True if swipe successful
        """
        try:
            self.gesture_helper.swipe_right(duration)
            return True
        except Exception as e:
            self.logger.error(f"Failed to swipe right: {str(e)}")
            return False
    
    def swipe_element_to_element(self, from_locator: Tuple[str, str], to_locator: Tuple[str, str], duration: int = 1000) -> bool:
        """
        Swipe from one element to another
        
        Args:
            from_locator (Tuple): Source element locator
            to_locator (Tuple): Target element locator
            duration (int): Swipe duration in milliseconds
        
        Returns:
            bool: True if swipe successful
        """
        try:
            from_element = self.wait_for_element(from_locator, 10, "visible")
            to_element = self.wait_for_element(to_locator, 10, "visible")
            
            self.driver.swipe(
                from_element.location['x'], from_element.location['y'],
                to_element.location['x'], to_element.location['y'],
                duration
            )
            
            log_step(f"Swiped from {from_locator} to {to_locator}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to swipe from {from_locator} to {to_locator}: {str(e)}")
            return False
    
    def scroll_to_element(self, locator: Tuple[str, str], max_scrolls: int = 10, direction: str = "down") -> bool:
        """
        Scroll to find an element
        
        Args:
            locator (Tuple): Element locator
            max_scrolls (int): Maximum number of scroll attempts
            direction (str): Scroll direction (up, down, left, right)
        
        Returns:
            bool: True if element found
        """
        scroll_methods = {
            "up": self.swipe_up,
            "down": self.swipe_down,
            "left": self.swipe_left,
            "right": self.swipe_right
        }
        
        if direction not in scroll_methods:
            raise ValueError(f"Invalid direction: {direction}")
        
        scroll_method = scroll_methods[direction]
        
        for i in range(max_scrolls):
            if self.is_element_visible(locator, 2):
                log_step(f"Found element after {i} scrolls: {locator}")
                return True
            
            scroll_method()
            
        self.logger.warning(f"Element not found after {max_scrolls} scrolls: {locator}")
        return False
    
    def pinch_zoom(self, scale: float = 2.0) -> bool:
        """
        Perform pinch zoom gesture
        
        Args:
            scale (float): Zoom scale (>1 for zoom in, <1 for zoom out)
        
        Returns:
            bool: True if zoom successful
        """
        try:
            center_x = self.screen_width // 2
            center_y = self.screen_height // 2
            
            # Calculate start and end positions for two fingers
            offset = 100
            
            if scale > 1:  # Zoom in
                start_offset = offset // 2
                end_offset = int(offset * scale)
            else:  # Zoom out
                start_offset = int(offset / scale)
                end_offset = offset // 2
            
            # First finger
            finger1 = TouchAction(self.driver)
            finger1.press(x=center_x - start_offset, y=center_y - start_offset)
            finger1.move_to(x=center_x - end_offset, y=center_y - end_offset)
            finger1.release()
            
            # Second finger
            finger2 = TouchAction(self.driver)
            finger2.press(x=center_x + start_offset, y=center_y + start_offset)
            finger2.move_to(x=center_x + end_offset, y=center_y + end_offset)
            finger2.release()
            
            # Perform multi-touch
            multi_action = MultiAction(self.driver)
            multi_action.add(finger1, finger2)
            multi_action.perform()
            
            log_step(f"Performed pinch zoom with scale: {scale}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to perform pinch zoom: {str(e)}")
            return False
    
    def hide_keyboard(self) -> bool:
        """
        Hide the keyboard if it's visible
        
        Returns:
            bool: True if keyboard hidden or not visible
        """
        try:
            if self.driver.is_keyboard_shown():
                self.driver.hide_keyboard()
                log_step("Keyboard hidden")
            return True
        except Exception as e:
            self.logger.warning(f"Could not hide keyboard: {str(e)}")
            return False
    
    def press_back_button(self) -> bool:
        """
        Press the device back button
        
        Returns:
            bool: True if successful
        """
        try:
            self.driver.back()
            log_step("Pressed back button")
            return True
        except Exception as e:
            self.logger.error(f"Failed to press back button: {str(e)}")
            return False
    
    def press_home_button(self) -> bool:
        """
        Press the device home button
        
        Returns:
            bool: True if successful
        """
        try:
            self.driver.press_keycode(3)  # Android home key
            log_step("Pressed home button")
            return True
        except Exception as e:
            self.logger.error(f"Failed to press home button: {str(e)}")
            return False
    
    def press_menu_button(self) -> bool:
        """
        Press the device menu button
        
        Returns:
            bool: True if successful
        """
        try:
            self.driver.press_keycode(82)  # Android menu key
            log_step("Pressed menu button")
            return True
        except Exception as e:
            self.logger.error(f"Failed to press menu button: {str(e)}")
            return False
    
    def rotate_device(self, orientation: str) -> bool:
        """
        Rotate device to specified orientation
        
        Args:
            orientation (str): Device orientation (PORTRAIT, LANDSCAPE)
        
        Returns:
            bool: True if rotation successful
        """
        try:
            from selenium.webdriver.common.by import By
            from appium.webdriver.common.mobileby import MobileBy
            
            if orientation.upper() == "PORTRAIT":
                self.driver.orientation = "PORTRAIT"
            elif orientation.upper() == "LANDSCAPE":
                self.driver.orientation = "LANDSCAPE"
            else:
                raise ValueError(f"Invalid orientation: {orientation}")
            
            # Update screen dimensions after rotation
            self.screen_size = self.driver.get_window_size()
            self.screen_width = self.screen_size['width']
            self.screen_height = self.screen_size['height']
            
            log_step(f"Rotated device to: {orientation}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to rotate device to {orientation}: {str(e)}")
            return False
    
    def take_screenshot(self, name: str = None) -> str:
        """
        Take screenshot of current screen
        
        Args:
            name (str): Screenshot name
        
        Returns:
            str: Screenshot file path
        """
        if name is None:
            name = f"{self.__class__.__name__}_mobile_screenshot"
        
        return take_screenshot(self.driver, name)
    
    def get_device_info(self) -> Dict[str, Any]:
        """
        Get device information
        
        Returns:
            Dict: Device information
        """
        try:
            info = {
                'platform_name': self.driver.capabilities.get('platformName'),
                'platform_version': self.driver.capabilities.get('platformVersion'),
                'device_name': self.driver.capabilities.get('deviceName'),
                'app_package': self.driver.capabilities.get('appPackage'),
                'app_activity': self.driver.capabilities.get('appActivity'),
                'screen_size': self.screen_size,
                'orientation': self.driver.orientation
            }
            return info
        except Exception as e:
            self.logger.error(f"Failed to get device info: {str(e)}")
            return {}
    
    def wait_for_page_load(self, timeout: int = 30) -> bool:
        """
        Wait for page to load by checking for page identifier
        
        Args:
            timeout (int): Timeout in seconds
        
        Returns:
            bool: True if page loaded
        """
        try:
            self.wait_for_element(self.page_identifier, timeout, "presence")
            self.logger.debug("Mobile page loaded successfully")
            return True
        except TimeoutException:
            self.logger.warning(f"Mobile page did not load within {timeout}s")
            return False
    
    def is_page_loaded(self) -> bool:
        """
        Check if page is loaded by verifying page identifier
        
        Returns:
            bool: True if page is loaded
        """
        return self.is_element_present(self.page_identifier, 5)
    
    def __str__(self) -> str:
        """String representation of the mobile page"""
        return f"{self.__class__.__name__}(device={self.get_device_info().get('device_name', 'Unknown')})"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        device_info = self.get_device_info()
        return f"{self.__class__.__name__}(platform={device_info.get('platform_name')}, device={device_info.get('device_name')})"