import pytest
import time
from utils.logger import log_test_start, log_test_end
from utils.data_loader import DataLoader
from pages.mobile.android.saucelabs_android_page import SauceLabsLoginPage as AndroidLoginPage, SauceLabsInventoryPage as AndroidInventoryPage
from pages.mobile.ios.saucelabs_ios_page import SauceLabsLoginPageIOS as IOSLoginPage, SauceLabsInventoryPageIOS as IOSInventoryPage


@pytest.mark.mobile
class TestMobileLogin:
    """移动端登录测试类 - 支持Android和iOS平台"""
    
    @pytest.fixture(autouse=True)
    def setup_test(self):
        """测试前置设置"""
        self.data_loader = DataLoader()
    
    @pytest.mark.parametrize("platform,login_page_class,inventory_page_class", [
        pytest.param("android", AndroidLoginPage, AndroidInventoryPage, marks=pytest.mark.android),
        pytest.param("ios", IOSLoginPage, IOSInventoryPage, marks=pytest.mark.ios),
    ])
    @pytest.mark.smoke
    def test_successful_login(self, mobile_driver, platform, login_page_class, inventory_page_class):
        """测试成功登录 - 支持Android和iOS平台"""
        start_time = time.time()
        test_name = f"{platform.upper()}成功登录测试"
        
        try:
            log_test_start(test_name)
            
            # 初始化页面对象
            login_page = login_page_class(mobile_driver)
            
            # 验证登录页面是否正确显示
            assert login_page.is_login_form_displayed(), f"{platform}登录表单未正确显示"
            
            # 执行登录操作
            username = "standard_user"
            password = "secret_sauce"
            inventory_page = login_page.login(username, password)
            
            # 验证登录成功，跳转到商品页面
            assert inventory_page.is_inventory_page_loaded(), f"{platform}商品页面未正确加载"
            
            # 验证商品页面标题
            expected_title = "PRODUCTS"
            actual_title = inventory_page.get_products_title()
            assert actual_title == expected_title, f"{platform}商品页面标题错误: 期望{expected_title}, 实际{actual_title}"
            
            # 验证商品数量大于0
            product_count = inventory_page.get_product_count()
            assert product_count > 0, f"{platform}商品数量应该大于0，实际为{product_count}"
            
            duration = time.time() - start_time
            log_test_end(test_name, "PASSED", duration)
            print(f"✅ {platform.upper()} 登录测试通过 - 发现 {product_count} 个商品")
            
        except Exception as e:
            duration = time.time() - start_time
            log_test_end(test_name, "FAILED", duration, str(e))
            raise
    
    # 注意：参数化的test_successful_login方法已经涵盖了Android和iOS测试
    # 如果需要单独运行特定平台的测试，可以使用pytest标记过滤：
    # pytest tests/mobile/test_mobile_login.py -m android --mobile
    # pytest tests/mobile/test_mobile_login.py -m ios --mobile