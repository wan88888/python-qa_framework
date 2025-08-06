from appium.webdriver.common.appiumby import AppiumBy
from pages.mobile.common.saucelabs_pages import SauceLabsLoginPageBase, SauceLabsInventoryPageBase
from utils.logger import log_step
import time

class SauceLabsLoginPage(SauceLabsLoginPageBase):
    """SauceLabs Sample App Android登录页面对象"""
    
    # Android特定的元素定位器
    @property
    def username_locator(self) -> tuple:
        return (AppiumBy.ACCESSIBILITY_ID, "test-Username")
    
    @property
    def password_locator(self) -> tuple:
        return (AppiumBy.ACCESSIBILITY_ID, "test-Password")
    
    @property
    def login_button_locator(self) -> tuple:
        return (AppiumBy.ACCESSIBILITY_ID, "test-LOGIN")
    
    @property
    def error_message_locator(self) -> tuple:
        return (AppiumBy.XPATH, "//android.view.ViewGroup[@content-desc='test-Error message']/android.widget.TextView")
    
    def __init__(self, driver):
        super().__init__(driver)
    
    def login(self, username: str = None, password: str = None) -> 'SauceLabsInventoryPage':
        """执行登录操作"""
        username = username or self.STANDARD_USER
        password = password or self.STANDARD_PASSWORD
        
        log_step(f"执行登录: {username}")
        self.enter_username(username)
        self.enter_password(password)
        self.tap_login_button()
        
        # 等待页面跳转
        time.sleep(2)
        
        return SauceLabsInventoryPage(self.driver)

class SauceLabsInventoryPage(SauceLabsInventoryPageBase):
    """SauceLabs Sample App Android商品页面对象"""
    
    # Android特定的元素定位器
    @property
    def products_title_locator(self) -> tuple:
        return (AppiumBy.XPATH, "//android.widget.TextView[@text='PRODUCTS']")
    
    @property
    def menu_button_locator(self) -> tuple:
        return (AppiumBy.ACCESSIBILITY_ID, "test-Menu")
    
    @property
    def cart_button_locator(self) -> tuple:
        return (AppiumBy.ACCESSIBILITY_ID, "test-Cart")
    
    @property
    def product_items_locator(self) -> tuple:
        return (AppiumBy.XPATH, "//android.view.ViewGroup[@content-desc='test-Item']")
    
    @property
    def add_to_cart_buttons_locator(self) -> tuple:
        return (AppiumBy.ACCESSIBILITY_ID, "test-ADD TO CART")
    
    def __init__(self, driver):
        super().__init__(driver)