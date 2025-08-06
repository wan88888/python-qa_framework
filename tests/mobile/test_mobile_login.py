import pytest
from pages.mobile.android.saucelabs_android_page import SauceLabsLoginPage as AndroidLoginPage, SauceLabsInventoryPage as AndroidInventoryPage
from pages.mobile.ios.saucelabs_ios_page import SauceLabsLoginPageIOS as IOSLoginPage, SauceLabsInventoryPageIOS as IOSInventoryPage
from utils.logger import log_step
from tests.base_test import BaseTest


@pytest.mark.mobile
@pytest.mark.parametrize("platform", ["android", "ios"])
class TestMobileLogin(BaseTest):
    """移动端登录测试"""
    
    def test_successful_login(self, mobile_driver, test_config, platform):
        """测试成功登录"""
        # 获取测试数据
        login_data = self.data_loader.load_json('mobile_test_data.json')['login']['valid_user']
        
        # 根据平台选择页面对象
        if platform == "android":
            login_page = AndroidLoginPage(mobile_driver)
            inventory_page = AndroidInventoryPage(mobile_driver)
        else:  # ios
            login_page = IOSLoginPage(mobile_driver)
            inventory_page = IOSInventoryPage(mobile_driver)
        
        # 执行登录
        log_step(f"在{platform}平台使用用户名 {login_data['username']} 登录")
        login_page.login(login_data['username'], login_data['password'])
        
        # 验证登录成功
        log_step("验证登录成功")
        assert inventory_page.is_inventory_page_loaded(), f"Should be on inventory page after successful login on {platform}"
        
        # 验证产品列表存在
        assert inventory_page.is_inventory_page_loaded(), f"Products should be displayed on inventory page on {platform}"