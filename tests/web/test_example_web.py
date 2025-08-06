import pytest
from pages.web.saucedemo_pages import SauceDemoLoginPage, SauceDemoInventoryPage
from utils.logger import log_step
from tests.base_test import BaseTest

@pytest.mark.web
@pytest.mark.smoke
class TestSauceDemoLogin(BaseTest):
    """SauceDemo登录测试"""
    

    
    def test_successful_login(self, web_driver, test_config):
        """测试成功登录"""
        base_url = self.get_base_url(test_config, 'web_url')
        
        # 获取测试数据
        login_data = self.data_loader.load_json('web_test_data.json')['login']['valid_user']
        
        # 创建页面对象
        login_page = SauceDemoLoginPage(web_driver)
        inventory_page = SauceDemoInventoryPage(web_driver)
        
        # 导航到登录页面
        log_step(f"导航到登录页面: {base_url}")
        login_page.navigate_to(base_url)
        
        # 执行登录
        log_step(f"使用用户名 {login_data['username']} 登录")
        login_page.login(login_data['username'], login_data['password'])
        
        # 验证登录成功
        log_step("验证登录成功")
        assert inventory_page.is_inventory_page_loaded(), "Should be on inventory page after successful login"
        
        # 验证页面标题
        expected_title = "Swag Labs"
        actual_title = inventory_page.get_page_title()
        assert actual_title == expected_title, f"Page title should be '{expected_title}', but got '{actual_title}'"
        
        # 验证产品列表存在
        assert inventory_page.get_inventory_items_count() > 0, "Products should be displayed on inventory page"