from appium.webdriver.common.appiumby import AppiumBy
from pages.mobile.common.saucelabs_pages import SauceLabsLoginPageBase, SauceLabsInventoryPageBase
import time


class SauceLabsLoginPageIOS(SauceLabsLoginPageBase):
    """SauceLabs iOS登录页面对象"""
    
    # iOS特定的元素定位器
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
        return (AppiumBy.XPATH, "//XCUIElementTypeOther[@name='test-Error message']")
    
    def login(self, username: str = None, password: str = None) -> 'SauceLabsInventoryPageIOS':
        """执行登录操作"""
        username = username or self.STANDARD_USER
        password = password or self.STANDARD_PASSWORD
        
        self.enter_username(username)
        self.enter_password(password)
        self.tap_login_button()
        
        # 等待页面跳转
        time.sleep(2)
        
        return SauceLabsInventoryPageIOS(self.driver)


class SauceLabsInventoryPageIOS(SauceLabsInventoryPageBase):
    """SauceLabs iOS商品页面对象"""
    
    # iOS特定的元素定位器
    @property
    def products_title_locator(self) -> tuple:
        return (AppiumBy.XPATH, "//XCUIElementTypeStaticText[@name='PRODUCTS']")
    
    @property
    def menu_button_locator(self) -> tuple:
        return (AppiumBy.ACCESSIBILITY_ID, "test-Menu")
    
    @property
    def cart_button_locator(self) -> tuple:
        return (AppiumBy.XPATH, "//XCUIElementTypeOther[@name='test-Cart']/XCUIElementTypeOther")
    
    @property
    def product_items_locator(self) -> tuple:
        return (AppiumBy.XPATH, "//XCUIElementTypeOther[@name='test-Item']")
    
    @property
    def add_to_cart_buttons_locator(self) -> tuple:
        return (AppiumBy.XPATH, "//XCUIElementTypeOther[contains(@name, 'test-ADD TO CART')]")