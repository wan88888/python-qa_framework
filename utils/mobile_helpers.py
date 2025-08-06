import time
from typing import Optional
from appium.webdriver.webdriver import WebDriver as AppiumWebDriver
from appium.webdriver.common.touch_action import TouchAction
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from .logger import get_logger

logger = get_logger(__name__)

class MobileElementHelper:
    """移动端元素操作助手类"""
    
    def __init__(self, driver: AppiumWebDriver, default_timeout: int = 10):
        self.driver = driver
        self.default_timeout = default_timeout
        self.wait = WebDriverWait(driver, default_timeout)
    
    def wait_for_element(self, locator: tuple, timeout: int = None, condition: str = "presence"):
        """等待元素出现"""
        timeout = timeout or self.default_timeout
        wait = WebDriverWait(self.driver, timeout)
        
        conditions = {
            "presence": EC.presence_of_element_located(locator),
            "visible": EC.visibility_of_element_located(locator),
            "clickable": EC.element_to_be_clickable(locator)
        }
        
        if condition not in conditions:
            raise ValueError(f"Invalid condition: {condition}. Available: {list(conditions.keys())}")
        
        try:
            element = wait.until(conditions[condition])
            logger.debug(f"Mobile element found: {locator} with condition: {condition}")
            return element
        except TimeoutException:
            logger.error(f"Mobile element not found: {locator} with condition: {condition} within {timeout}s")
            raise
    
    def safe_tap(self, locator: tuple, timeout: int = None) -> bool:
        """安全点击移动端元素"""
        timeout = timeout or self.default_timeout
        try:
            element = self.wait_for_element(locator, timeout, "clickable")
            element.click()
            logger.debug(f"Successfully tapped element: {locator}")
            return True
        except Exception as e:
            logger.error(f"Failed to tap element {locator}: {str(e)}")
            return False
    
    def safe_send_keys(self, locator: tuple, text: str, timeout: int = None, clear_first: bool = True) -> bool:
        """安全输入文本到移动端元素"""
        timeout = timeout or self.default_timeout
        try:
            element = self.wait_for_element(locator, timeout, "visible")
            
            if clear_first:
                element.clear()
            
            element.send_keys(text)
            logger.debug(f"Successfully sent keys to mobile element: {locator}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send keys to mobile element {locator}: {str(e)}")
            return False
    
    def get_element_text(self, locator: tuple, timeout: int = None) -> Optional[str]:
        """获取移动端元素文本"""
        timeout = timeout or self.default_timeout
        try:
            element = self.wait_for_element(locator, timeout, "visible")
            text = element.text.strip()
            logger.debug(f"Got text from mobile element {locator}: {text}")
            return text
        except Exception as e:
            logger.error(f"Failed to get text from mobile element {locator}: {str(e)}")
            return None
    
    def is_element_present(self, locator: tuple, timeout: int = 5) -> bool:
        """检查移动端元素是否存在"""
        try:
            self.wait_for_element(locator, timeout, "presence")
            return True
        except TimeoutException:
            return False

class MobileGestureHelper:
    """移动端手势操作助手类"""
    
    def __init__(self, driver: AppiumWebDriver):
        self.driver = driver
        self.screen_size = driver.get_window_size()
    
    def swipe_up(self, duration: int = 1000) -> None:
        """向上滑动"""
        start_x = self.screen_size['width'] // 2
        start_y = int(self.screen_size['height'] * 0.8)
        end_y = int(self.screen_size['height'] * 0.2)
        
        self.driver.swipe(start_x, start_y, start_x, end_y, duration)
        logger.debug("Swiped up")
    
    def swipe_down(self, duration: int = 1000) -> None:
        """向下滑动"""
        start_x = self.screen_size['width'] // 2
        start_y = int(self.screen_size['height'] * 0.2)
        end_y = int(self.screen_size['height'] * 0.8)
        
        self.driver.swipe(start_x, start_y, start_x, end_y, duration)
        logger.debug("Swiped down")
    
    def swipe_left(self, duration: int = 1000) -> None:
        """向左滑动"""
        start_x = int(self.screen_size['width'] * 0.8)
        start_y = self.screen_size['height'] // 2
        end_x = int(self.screen_size['width'] * 0.2)
        
        self.driver.swipe(start_x, start_y, end_x, start_y, duration)
        logger.debug("Swiped left")
    
    def swipe_right(self, duration: int = 1000) -> None:
        """向右滑动"""
        start_x = int(self.screen_size['width'] * 0.2)
        start_y = self.screen_size['height'] // 2
        end_x = int(self.screen_size['width'] * 0.8)
        
        self.driver.swipe(start_x, start_y, end_x, start_y, duration)
        logger.debug("Swiped right")
    
    def long_press(self, locator: tuple, duration: int = 2000) -> bool:
        """长按元素"""
        try:
            element_helper = MobileElementHelper(self.driver)
            element = element_helper.wait_for_element(locator, 10, "clickable")
            
            touch_action = TouchAction(self.driver)
            touch_action.long_press(element, duration=duration).release().perform()
            
            logger.debug(f"Long pressed element: {locator} for {duration}ms")
            return True
        except Exception as e:
            logger.error(f"Failed to long press element {locator}: {str(e)}")
            return False
    
    def tap_coordinates(self, x: int, y: int) -> bool:
        """点击指定坐标"""
        try:
            touch_action = TouchAction(self.driver)
            touch_action.tap(x=x, y=y).perform()
            logger.debug(f"Tapped coordinates: ({x}, {y})")
            return True
        except Exception as e:
            logger.error(f"Failed to tap coordinates ({x}, {y}): {str(e)}")
            return False
    
    def scroll_to_element(self, locator: tuple, max_scrolls: int = 5) -> bool:
        """滚动到元素可见"""
        element_helper = MobileElementHelper(self.driver)
        
        for i in range(max_scrolls):
            if element_helper.is_element_present(locator, timeout=2):
                logger.debug(f"Element found after {i} scrolls: {locator}")
                return True
            
            self.swipe_up()
            time.sleep(1)
        
        logger.warning(f"Element not found after {max_scrolls} scrolls: {locator}")
        return False