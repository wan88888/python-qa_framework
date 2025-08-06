import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from pages.base_web import BasePage
from utils.helpers import wait_for_element, safe_click, safe_send_keys, take_screenshot
from utils.logger import log_test_start, log_test_end, log_step
from utils.data_loader import DataLoader
from pages.web.saucedemo_pages import SauceDemoLoginPage, SauceDemoInventoryPage

@pytest.mark.web
@pytest.mark.smoke
class TestSauceDemoLogin:
    """SauceDemo登录功能测试"""
    
    def setup_method(self, method):
        """测试方法前置操作"""
        log_test_start(method.__name__)
        self.data_loader = DataLoader()
    
    def teardown_method(self, method):
        """测试方法后置操作"""
        log_test_end(method.__name__, "PASSED", 0.0)
    

    
    def test_successful_login(self, web_driver, test_config):
        """测试成功登录功能"""
        # 获取测试数据
        username = "standard_user"
        password = "secret_sauce"
        base_url = test_config['environments'][test_config['current_env']].get('web_url', 'https://www.saucedemo.com')
        
        # 创建页面对象并导航
        login_page = SauceDemoLoginPage(web_driver, base_url)
        login_page.navigate_to()
        
        # 执行登录
        inventory_page = login_page.login(username, password)
        
        # 验证登录成功
        assert inventory_page.is_inventory_page_loaded(), "Should be on inventory page after login"
        
        # 验证产品列表显示
        products_count = inventory_page.get_products_count()
        assert products_count > 0, "Should have products displayed"
        
        # 截图
        take_screenshot(web_driver, "saucedemo_inventory_page")