from abc import ABC, abstractmethod
from appium.webdriver.common.appiumby import AppiumBy
from pages.base_mobile import BaseMobilePage
from utils.logger import log_step
import time


class SauceLabsLoginPageBase(BaseMobilePage, ABC):
    """SauceLabs登录页面抽象基类"""
    
    # 通用用户凭据
    STANDARD_USER = "standard_user"
    LOCKED_USER = "locked_out_user"
    PROBLEM_USER = "problem_user"
    PERFORMANCE_GLITCH_USER = "performance_glitch_user"
    STANDARD_PASSWORD = "secret_sauce"
    
    @property
    def endpoint_path(self) -> str:
        return "/login"
    
    @property
    @abstractmethod
    def username_locator(self) -> tuple:
        """用户名输入框定位器"""
        pass
    
    @property
    @abstractmethod
    def password_locator(self) -> tuple:
        """密码输入框定位器"""
        pass
    
    @property
    @abstractmethod
    def login_button_locator(self) -> tuple:
        """登录按钮定位器"""
        pass
    
    @property
    @abstractmethod
    def error_message_locator(self) -> tuple:
        """错误消息定位器"""
        pass
    
    @property
    def page_identifier(self) -> tuple:
        """页面唯一标识符"""
        return self.username_locator
    
    def enter_username(self, username: str):
        """输入用户名"""
        log_step(f"输入用户名: {username}")
        self.send_keys_to_element(self.username_locator, username)
        return self
    
    def enter_password(self, password: str):
        """输入密码"""
        log_step(f"输入密码: {password}")
        self.send_keys_to_element(self.password_locator, password)
        return self
    
    def tap_login_button(self):
        """点击登录按钮"""
        log_step("点击登录按钮")
        self.tap_element(self.login_button_locator)
        return self
    
    def get_error_message(self) -> str:
        """获取错误消息"""
        try:
            error_text = self.get_element_text(self.error_message_locator)
            log_step(f"获取错误消息: {error_text}")
            return error_text or ""
        except:
            return ""
    
    def is_login_form_displayed(self) -> bool:
        """检查登录表单是否显示"""
        try:
            log_step("等待登录表单加载...")
            self.wait_for_element(self.username_locator, timeout=15)
            self.wait_for_element(self.password_locator, timeout=10)
            self.wait_for_element(self.login_button_locator, timeout=10)
            log_step("登录表单已显示")
            return True
        except Exception as e:
            log_step(f"登录表单未显示，错误: {str(e)}")
            return False
    
    @abstractmethod
    def login(self, username: str = None, password: str = None):
        """执行登录操作，返回商品页面对象"""
        pass


class SauceLabsInventoryPageBase(BaseMobilePage, ABC):
    """SauceLabs商品页面抽象基类"""
    
    @property
    def endpoint_path(self) -> str:
        return "/inventory"
    
    @property
    @abstractmethod
    def products_title_locator(self) -> tuple:
        """商品标题定位器"""
        pass
    
    @property
    @abstractmethod
    def menu_button_locator(self) -> tuple:
        """菜单按钮定位器"""
        pass
    
    @property
    @abstractmethod
    def cart_button_locator(self) -> tuple:
        """购物车按钮定位器"""
        pass
    
    @property
    @abstractmethod
    def product_items_locator(self) -> tuple:
        """商品项定位器"""
        pass
    
    @property
    @abstractmethod
    def add_to_cart_buttons_locator(self) -> tuple:
        """添加到购物车按钮定位器"""
        pass
    
    @property
    def page_identifier(self) -> tuple:
        """页面唯一标识符"""
        return self.products_title_locator
    
    def is_inventory_page_loaded(self) -> bool:
        """检查商品页面是否加载完成"""
        try:
            self.wait_for_element(self.products_title_locator, timeout=10)
            return True
        except:
            return False
    
    def get_products_title(self) -> str:
        """获取商品页面标题"""
        try:
            return self.get_element_text(self.products_title_locator) or ""
        except:
            return ""
    
    def tap_menu_button(self):
        """点击菜单按钮"""
        log_step("点击菜单按钮")
        self.tap_element(self.menu_button_locator)
        return self
    
    def tap_cart_button(self):
        """点击购物车按钮"""
        log_step("点击购物车按钮")
        self.tap_element(self.cart_button_locator)
        return self
    
    def add_first_product_to_cart(self) -> bool:
        """添加第一个商品到购物车"""
        log_step("添加第一个商品到购物车")
        try:
            add_buttons = self.wait_for_elements(self.add_to_cart_buttons_locator, timeout=10)
            if add_buttons:
                add_buttons[0].click()
                return True
            return False
        except:
            return False
    
    def get_product_count(self) -> int:
        """获取商品数量"""
        try:
            products = self.wait_for_elements(self.product_items_locator, timeout=5, min_count=0)
            return len(products)
        except:
            return 0