# Python QA 自动化测试框架

基于 Python 使用 Selenium、PyTest、Requests、Appium 构建的模块化 QA 框架，支持跨 Web、API 和移动设备的自动化测试。

## 🚀 特性

- **模块化设计**: 完全可扩展的架构，支持快速添加新的测试用例
- **跨平台支持**: 支持 Web、API 和移动设备测试
- **虚拟环境管理**: 使用 requirements.txt 管理依赖
- **可重用组件**: 基于 Page Object Model (POM) 设计模式
- **结构化报告**: 支持 HTML、Allure 等多种报告格式
- **灵活配置**: 支持多环境配置（开发、测试、生产）
- **强大的日志系统**: 详细的测试执行日志和错误追踪
- **数据驱动测试**: 支持从多种数据源加载测试数据

## 📁 项目结构

```
qa_framework/
├── tests/                    # 测试用例目录
│   ├── web/                 # Web 测试用例
│   ├── api/                 # API 测试用例
│   └── mobile/              # 移动端测试用例
├── pages/                   # Page Object Model (POM)
│   ├── base_page.py        # Web 页面基类
│   ├── base_mobile_page.py # 移动页面基类
│   └── base_api.py         # API 基类
├── utils/                   # 工具类和辅助函数
│   ├── config_manager.py   # 配置管理
│   ├── logger.py           # 日志管理
│   ├── data_loader.py      # 数据加载器
│   └── helpers.py          # 通用辅助函数
├── reports/                 # 测试报告目录
│   ├── html/               # HTML 报告
│   ├── allure/             # Allure 报告
│   └── screenshots/        # 截图
├── config/                  # 配置文件
│   └── config.yaml         # 主配置文件
├── conftest.py             # pytest 配置文件
├── requirements.txt        # 项目依赖
└── README.md              # 项目说明文档
```

## 🛠️ 环境设置

### 1. 克隆项目

```bash
git clone <repository-url>
cd qa_framework
```

### 2. 创建虚拟环境

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境

编辑 `config/config.yaml` 文件，配置测试环境信息：

```yaml
environments:
  dev:
    web:
      base_url: "https://dev.example.com"
    api:
      base_url: "https://api-dev.example.com"
    mobile:
      app_path: "/path/to/dev-app.apk"
```

## 🧪 运行测试

### Web 测试

```bash
# 运行所有 Web 测试
pytest tests/web/ -v

# 运行特定浏览器的测试
pytest tests/web/ --browser=chrome

# 无头模式运行
pytest tests/web/ --headless

# 运行冒烟测试
pytest tests/web/ -m smoke
```

### API 测试

```bash
# 运行所有 API 测试
pytest tests/api/ -v

# 运行关键 API 测试
pytest tests/api/ -m critical

# 运行回归测试
pytest tests/api/ -m regression
```

### 移动端测试

```bash
# 运行移动端测试（需要先启动 Appium 服务）
appium &
pytest tests/mobile/ -v --mobile

# 运行 Android 测试
pytest tests/mobile/ --platform=android

# 运行 iOS 测试
pytest tests/mobile/ --platform=ios
```

### 并行测试

```bash
# 并行运行测试（使用 4 个进程）
pytest tests/ -n 4

# 失败重试
pytest tests/ --reruns 2
```

### 环境切换

```bash
# 在不同环境运行测试
pytest tests/ --env=dev
pytest tests/ --env=staging
pytest tests/ --env=prod
```

## 📊 测试报告

### HTML 报告

```bash
# 生成 HTML 报告
pytest tests/ --html=reports/html/report.html --self-contained-html
```

### Allure 报告

```bash
# 生成 Allure 报告数据
pytest tests/ --alluredir=reports/allure

# 启动 Allure 服务查看报告
allure serve reports/allure
```

## 🔧 配置说明

### 浏览器配置

在 `config/config.yaml` 中配置浏览器选项：

```yaml
browser:
  default: "chrome"
  headless: false
  window_size: "1920,1080"
  implicit_wait: 10
  page_load_timeout: 30
  script_timeout: 30
```

### 移动设备配置

框架支持 Android 和 iOS 两个平台的移动测试：

```yaml
mobile:
  # Android 配置
  android:
    platform_name: "Android"
    platform_version: "14.0"
    device_name: "R68T501K8KK"
    app_package: "com.swaglabsmobileapp"
    app_activity: ".MainActivity"
    automation_name: "UiAutomator2"
    appium_server: "http://localhost:4723"
  
  # iOS 配置
  ios:
    platform_name: "iOS"
    platform_version: "17.0"
    device_name: "iPhone 15"
    bundle_id: "com.swaglabsmobileapp"
    automation_name: "XCUITest"
    appium_server: "http://localhost:4723"
    # iOS 特定配置
    xcodeOrgId: "YOUR_TEAM_ID"
    xcodeSigningId: "iPhone Developer"
    updatedWDABundleId: "com.yourcompany.WebDriverAgentRunner"
    useNewWDA: true
    wdaLocalPort: 8100
  
  # 默认平台
  default_platform: "android"
```

### API 配置

```yaml
api:
  timeout: 30
  retries: 3
  headers:
    Content-Type: "application/json"
    Accept: "application/json"
```

## 📝 编写测试用例

### Web 测试示例

```python
import pytest
from pages.base_web import BasePage

class LoginPage(BasePage):
    @property
    def endpoint_path(self) -> str:
        return "/login"
    
    USERNAME_INPUT = (By.ID, "username")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-btn")
    
    def login(self, username, password):
        self.send_keys(*self.USERNAME_INPUT, username)
        self.send_keys(*self.PASSWORD_INPUT, password)
        self.click(*self.LOGIN_BUTTON)

@pytest.mark.web
def test_login(web_driver, config):
    login_page = LoginPage(web_driver)
    login_page.navigate_to(config.get_base_url())
    login_page.login("testuser", "password")
    assert "dashboard" in login_page.get_current_url()
```

### API 测试示例

```python
import pytest
from pages.base_api import BaseAPI

class UserAPI(BaseAPI):
    @property
    def endpoint_path(self) -> str:
        return "/users"
    
    def get_user(self, user_id):
        return self.get(endpoint=f"/users/{user_id}")
    
    def create_user(self, user_data):
        return self.post(json_data=user_data)

@pytest.mark.api
def test_get_user(api_session, config):
    user_api = UserAPI(config.get_api_base_url(), api_session)
    response = user_api.get_user(1)
    
    assert user_api.validate_response_status(response, 200)
    user_data = response.json()
    assert "id" in user_data
    assert "name" in user_data
```

### 移动端测试示例

#### Android 测试示例

```python
import pytest
from pages.mobile.android.saucelabs_android_page import SauceLabsLoginPage, SauceLabsInventoryPage

@pytest.mark.mobile
@pytest.mark.android
def test_successful_login(mobile_driver):
    # 初始化页面对象
    login_page = SauceLabsLoginPage(mobile_driver)
    inventory_page = SauceLabsInventoryPage(mobile_driver)
    
    # 验证登录表单显示
    assert login_page.is_login_form_displayed(), "登录表单应该显示"
    
    # 执行登录
    login_page.login()
    
    # 验证成功登录
    assert inventory_page.is_inventory_page_loaded(), "登录后应导航到产品页面"
    
    # 验证产品标题
    products_title = inventory_page.get_products_title()
    assert products_title == "PRODUCTS", f"期望 'PRODUCTS'，得到 '{products_title}'"
    
    # 验证产品显示
    product_count = inventory_page.get_product_count()
    assert product_count > 0, "产品页面应显示产品"
```

#### iOS 测试示例

```python
import pytest
from pages.mobile.ios.saucelabs_ios_page import SauceLabsLoginPageIOS, SauceLabsInventoryPageIOS

@pytest.mark.mobile
@pytest.mark.ios
def test_successful_login_ios(mobile_driver):
    # 初始化页面对象
    login_page = SauceLabsLoginPageIOS(mobile_driver)
    inventory_page = SauceLabsInventoryPageIOS(mobile_driver)
    
    # 验证登录表单显示
    assert login_page.is_login_form_displayed(), "登录表单应该显示"
    
    # 执行登录
    login_page.login()
    
    # 验证成功登录
    assert inventory_page.is_inventory_page_loaded(), "登录后应导航到产品页面"
    
    # 验证产品标题
    products_title = inventory_page.get_products_title()
    assert products_title == "PRODUCTS", f"期望 'PRODUCTS'，得到 '{products_title}'"
    
    # 验证产品显示
    product_count = inventory_page.get_product_count()
    assert product_count > 0, "产品页面应显示产品"
```

#### 跨平台测试示例

```python
import pytest

@pytest.mark.mobile
def test_login_cross_platform(mobile_driver, test_config):
    # 根据当前平台选择相应的页面对象
    platform = test_config.get('mobile_platform', 'android')
    
    if platform.lower() == 'ios':
        from pages.mobile.ios.saucelabs_ios_page import SauceLabsLoginPageIOS as LoginPage
        from pages.mobile.ios.saucelabs_ios_page import SauceLabsInventoryPageIOS as InventoryPage
    else:  # 默认使用 Android
        from pages.mobile.android.saucelabs_android_page import SauceLabsLoginPage as LoginPage
        from pages.mobile.android.saucelabs_android_page import SauceLabsInventoryPage as InventoryPage
    
    # 初始化页面对象
    login_page = LoginPage(mobile_driver)
    inventory_page = InventoryPage(mobile_driver)
    
    # 执行登录
    login_page.login()
    
    # 验证成功登录
    assert inventory_page.is_inventory_page_loaded(), "登录后应导航到产品页面"
```

## 🎯 测试标记

框架支持以下测试标记：

- `@pytest.mark.web` - Web 测试
- `@pytest.mark.api` - API 测试
- `@pytest.mark.mobile` - 移动端测试
- `@pytest.mark.android` - Android 平台测试
- `@pytest.mark.ios` - iOS 平台测试
- `@pytest.mark.smoke` - 冒烟测试
- `@pytest.mark.regression` - 回归测试
- `@pytest.mark.critical` - 关键测试
- `@pytest.mark.slow` - 慢速测试

## 📈 数据驱动测试

### 使用 DataLoader

```python
from utils.data_loader import DataLoader

def test_with_data():
    data_loader = DataLoader()
    
    # 从 JSON 文件加载数据
    test_data = data_loader.load_json("test_data.json")
    
    # 生成测试数据
    users = data_loader.generate_test_data('users', count=5)
    
    # 使用数据进行测试
    for user in users:
        # 执行测试逻辑
        pass
```

### 参数化测试

```python
@pytest.mark.parametrize("username,password,expected", [
    ("valid_user", "valid_pass", True),
    ("invalid_user", "invalid_pass", False),
    ("", "", False)
])
def test_login_scenarios(username, password, expected):
    # 测试逻辑
    pass
```

## 🔍 调试和故障排除

### 查看日志

```bash
# 查看详细日志
pytest tests/ -v -s --log-cli-level=DEBUG

# 查看日志文件
tail -f logs/test.log
```

### 截图调试

测试失败时会自动截图，截图保存在 `reports/screenshots/` 目录。

### 常见问题

1. **WebDriver 问题**
   - 确保安装了正确版本的 WebDriver
   - 使用 `webdriver-manager` 自动管理驱动

2. **Appium 连接问题**
   - 确保 Appium 服务正在运行
   - 检查设备连接状态
   - 验证应用包名和活动名

3. **API 测试失败**
   - 检查网络连接
   - 验证 API 端点和认证信息
   - 查看 API 响应日志

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 📞 支持

如有问题或建议，请：

1. 查看 [FAQ](docs/FAQ.md)
2. 提交 [Issue](https://github.com/your-repo/issues)
3. 联系维护团队

## 🔄 更新日志

### v1.0.0
- 初始版本发布
- 支持 Web、API、移动端测试
- 完整的 POM 架构
- 多环境配置支持
- HTML 和 Allure 报告

---

**Happy Testing! 🎉**