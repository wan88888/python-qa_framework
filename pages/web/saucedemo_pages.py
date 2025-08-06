from typing import Optional
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from pages.base_web import BasePage
from utils.logger import log_step


class SauceDemoLoginPage(BasePage):
    """SauceDemo登录页面"""
    
    # 页面元素定位器
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    LOGO = (By.CLASS_NAME, "login_logo")
    
    @property
    def page_title(self) -> str:
        return "Swag Labs"
    
    @property
    def page_url(self) -> str:
        return "/"
    
    def __init__(self, driver: WebDriver, base_url: str = "https://www.saucedemo.com"):
        super().__init__(driver, base_url)
    
    def is_login_page_loaded(self) -> bool:
        """检查登录页面是否加载完成"""
        try:
            # 检查关键元素是否存在
            self.wait_for_element(self.USERNAME_INPUT, timeout=10)
            self.wait_for_element(self.PASSWORD_INPUT, timeout=5)
            self.wait_for_element(self.LOGIN_BUTTON, timeout=5)
            return True
        except Exception as e:
            self.logger.error(f"Login page not loaded: {str(e)}")
            return False
    
    def is_login_form_displayed(self) -> bool:
        """检查登录表单是否显示"""
        try:
            username_visible = self.wait_for_element(self.USERNAME_INPUT, timeout=5, condition="visible")
            password_visible = self.wait_for_element(self.PASSWORD_INPUT, timeout=5, condition="visible")
            button_visible = self.wait_for_element(self.LOGIN_BUTTON, timeout=5, condition="visible")
            return username_visible and password_visible and button_visible
        except Exception:
            return False
    
    def attempt_login(self, username: str, password: str) -> None:
        """尝试登录（不返回页面对象，用于测试失败场景）"""
        log_step(f"尝试使用用户名 {username} 登录")
        
        # 输入用户名
        if not self.enter_username(username):
            raise Exception("Failed to enter username")
        
        # 输入密码
        if not self.enter_password(password):
            raise Exception("Failed to enter password")
        
        # 点击登录按钮
        if not self.click_login_button():
            raise Exception("Failed to click login button")
        
        # 等待页面响应
        self.wait_for_page_load(timeout=3)
    
    def is_logo_displayed(self) -> bool:
        """检查logo是否显示"""
        try:
            logo_element = self.wait_for_element(self.LOGO, timeout=5, condition="visible")
            return logo_element.is_displayed()
        except Exception:
            return False
    
    def enter_username(self, username: str) -> bool:
        """输入用户名"""
        log_step(f"输入用户名: {username}")
        return self.send_keys_to_element(self.USERNAME_INPUT, username)
    
    def enter_password(self, password: str) -> bool:
        """输入密码"""
        log_step("输入密码")
        return self.send_keys_to_element(self.PASSWORD_INPUT, password)
    
    def click_login_button(self) -> bool:
        """点击登录按钮"""
        log_step("点击登录按钮")
        return self.click_element(self.LOGIN_BUTTON)
    
    def login(self, username: str, password: str) -> 'SauceDemoInventoryPage':
        """执行登录操作"""
        log_step(f"使用用户名 {username} 登录")
        
        # 输入用户名
        if not self.enter_username(username):
            raise Exception("Failed to enter username")
        
        # 输入密码
        if not self.enter_password(password):
            raise Exception("Failed to enter password")
        
        # 点击登录按钮
        if not self.click_login_button():
            raise Exception("Failed to click login button")
        
        # 等待页面跳转
        self.wait_for_page_load()
        
        # 返回库存页面对象
        return SauceDemoInventoryPage(self.driver, self.base_url)
    
    def get_error_message(self) -> Optional[str]:
        """获取错误消息"""
        try:
            # 等待错误消息出现
            self.wait_for_element(self.ERROR_MESSAGE, timeout=5, condition="visible")
            return self.get_element_text(self.ERROR_MESSAGE)
        except Exception:
            return ""
    
    def is_error_displayed(self) -> bool:
        """检查是否显示错误消息"""
        try:
            error_element = self.wait_for_element(self.ERROR_MESSAGE, timeout=3, condition="visible")
            return error_element.is_displayed()
        except Exception:
            return False


class SauceDemoInventoryPage(BasePage):
    """SauceDemo商品库存页面"""
    
    # 页面元素定位器
    INVENTORY_CONTAINER = (By.ID, "inventory_container")
    INVENTORY_ITEMS = (By.CLASS_NAME, "inventory_item")
    SHOPPING_CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    SHOPPING_CART_LINK = (By.CLASS_NAME, "shopping_cart_link")
    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")
    PRODUCT_SORT_DROPDOWN = (By.CLASS_NAME, "product_sort_container")
    
    @property
    def page_title(self) -> str:
        return "Swag Labs"
    
    @property
    def page_url(self) -> str:
        return "/inventory.html"
    
    def __init__(self, driver: WebDriver, base_url: str = "https://www.saucedemo.com"):
        super().__init__(driver, base_url)
    
    def is_inventory_page_loaded(self) -> bool:
        """检查库存页面是否加载完成"""
        try:
            self.wait_for_element(self.INVENTORY_CONTAINER, timeout=10)
            return True
        except Exception as e:
            self.logger.error(f"Inventory page not loaded: {str(e)}")
            return False
    
    def get_inventory_items_count(self) -> int:
        """获取商品数量"""
        try:
            items = self.wait_for_elements(self.INVENTORY_ITEMS, timeout=10)
            return len(items)
        except Exception:
            return 0
    
    def get_products_count(self) -> int:
        """获取产品数量（别名方法）"""
        return self.get_inventory_items_count()
    
    def get_cart_items_count(self) -> int:
        """获取购物车商品数量"""
        try:
            badge_text = self.get_element_text(self.SHOPPING_CART_BADGE, timeout=3)
            return int(badge_text) if badge_text else 0
        except Exception:
            return 0
    
    def add_item_to_cart(self, item_name: str) -> bool:
        """添加商品到购物车"""
        log_step(f"添加商品到购物车: {item_name}")
        try:
            # 构建添加到购物车按钮的定位器
            add_button_id = f"add-to-cart-{item_name.lower().replace(' ', '-')}"
            add_button = (By.ID, add_button_id)
            return self.click_element(add_button)
        except Exception as e:
            self.logger.error(f"Failed to add item to cart: {str(e)}")
            return False
    
    def click_shopping_cart(self) -> 'SauceDemoCartPage':
        """点击购物车"""
        log_step("点击购物车")
        if self.click_element(self.SHOPPING_CART_LINK):
            return SauceDemoCartPage(self.driver, self.base_url)
        else:
            raise Exception("Failed to click shopping cart")
    
    def logout(self) -> 'SauceDemoLoginPage':
        """退出登录"""
        log_step("退出登录")
        
        # 点击菜单按钮
        if not self.click_element(self.MENU_BUTTON):
            raise Exception("Failed to click menu button")
        
        # 点击退出链接
        if not self.click_element(self.LOGOUT_LINK):
            raise Exception("Failed to click logout link")
        
        # 等待页面跳转
        self.wait_for_page_load()
        
        return SauceDemoLoginPage(self.driver, self.base_url)


class SauceDemoCartPage(BasePage):
    """SauceDemo购物车页面"""
    
    # 页面元素定位器
    CART_ITEMS = (By.CLASS_NAME, "cart_item")
    CHECKOUT_BUTTON = (By.ID, "checkout")
    CONTINUE_SHOPPING_BUTTON = (By.ID, "continue-shopping")
    
    @property
    def page_title(self) -> str:
        return "Swag Labs"
    
    @property
    def page_url(self) -> str:
        return "/cart.html"
    
    def __init__(self, driver: WebDriver, base_url: str = "https://www.saucedemo.com"):
        super().__init__(driver, base_url)
    
    def get_cart_items_count(self) -> int:
        """获取购物车中商品数量"""
        try:
            items = self.wait_for_elements(self.CART_ITEMS, timeout=10)
            return len(items)
        except Exception:
            return 0
    
    def click_checkout(self) -> bool:
        """点击结账按钮"""
        log_step("点击结账按钮")
        return self.click_element(self.CHECKOUT_BUTTON)
    
    def continue_shopping(self) -> 'SauceDemoInventoryPage':
        """继续购物"""
        log_step("继续购物")
        if self.click_element(self.CONTINUE_SHOPPING_BUTTON):
            return SauceDemoInventoryPage(self.driver, self.base_url)
        else:
            raise Exception("Failed to continue shopping")