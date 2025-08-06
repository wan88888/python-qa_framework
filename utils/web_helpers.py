import time
import functools
from typing import Callable, Any, List, Optional
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.common.exceptions import TimeoutException
from .logger import get_logger

logger = get_logger(__name__)

class WebElementHelper:
    """Web元素操作助手类"""
    
    def __init__(self, driver: WebDriver, default_timeout: int = 10):
        self.driver = driver
        self.default_timeout = default_timeout
        self.wait = WebDriverWait(driver, default_timeout)
    
    def wait_for_element(self, locator: tuple, timeout: int = None, condition: str = "presence") -> WebElement:
        """等待元素出现"""
        timeout = timeout or self.default_timeout
        wait = WebDriverWait(self.driver, timeout)
        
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
    
    def wait_for_elements(self, locator: tuple, timeout: int = None, min_count: int = 1) -> List[WebElement]:
        """等待多个元素"""
        timeout = timeout or self.default_timeout
        wait = WebDriverWait(self.driver, timeout)
        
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
    
    def safe_click(self, locator: tuple, timeout: int = None) -> bool:
        """安全点击元素"""
        timeout = timeout or self.default_timeout
        try:
            element = self.wait_for_element(locator, timeout, "clickable")
            
            # 滚动到元素可见
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)
            
            # 尝试常规点击
            try:
                element.click()
                logger.debug(f"Successfully clicked element: {locator}")
                return True
            except Exception:
                # 回退到JavaScript点击
                self.driver.execute_script("arguments[0].click();", element)
                logger.debug(f"Successfully clicked element using JavaScript: {locator}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to click element {locator}: {str(e)}")
            return False
    
    def safe_send_keys(self, locator: tuple, text: str, timeout: int = None, clear_first: bool = True) -> bool:
        """安全输入文本"""
        timeout = timeout or self.default_timeout
        try:
            element = self.wait_for_element(locator, timeout, "visible")
            
            if clear_first:
                element.clear()
            
            element.send_keys(text)
            logger.debug(f"Successfully sent keys to element: {locator}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send keys to element {locator}: {str(e)}")
            return False
    
    def get_element_text(self, locator: tuple, timeout: int = None) -> Optional[str]:
        """获取元素文本"""
        timeout = timeout or self.default_timeout
        try:
            element = self.wait_for_element(locator, timeout, "visible")
            text = element.text.strip()
            logger.debug(f"Got text from element {locator}: {text}")
            return text
        except Exception as e:
            logger.error(f"Failed to get text from element {locator}: {str(e)}")
            return None
    
    def is_element_present(self, locator: tuple, timeout: int = 5) -> bool:
        """检查元素是否存在"""
        try:
            self.wait_for_element(locator, timeout, "presence")
            return True
        except TimeoutException:
            return False
    
    def is_element_visible(self, locator: tuple, timeout: int = 5) -> bool:
        """检查元素是否可见"""
        try:
            self.wait_for_element(locator, timeout, "visible")
            return True
        except TimeoutException:
            return False

class WebPageHelper:
    """Web页面操作助手类"""
    
    def __init__(self, driver: WebDriver):
        self.driver = driver
    
    def wait_for_page_load(self, timeout: int = 30) -> bool:
        """等待页面加载完成"""
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            logger.debug("Page loaded completely")
            return True
        except TimeoutException:
            logger.warning(f"Page did not load completely within {timeout}s")
            return False
    
    def scroll_to_element(self, locator: tuple) -> bool:
        """滚动到元素"""
        try:
            element_helper = WebElementHelper(self.driver)
            element = element_helper.wait_for_element(locator, 10, "presence")
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)
            logger.debug(f"Scrolled to element: {locator}")
            return True
        except Exception as e:
            logger.error(f"Failed to scroll to element {locator}: {str(e)}")
            return False
    
    def scroll_to_bottom(self) -> None:
        """滚动到页面底部"""
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)
        logger.debug("Scrolled to bottom of page")
    
    def scroll_to_top(self) -> None:
        """滚动到页面顶部"""
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1)
        logger.debug("Scrolled to top of page")