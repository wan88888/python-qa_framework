import pytest
import os
import yaml
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from appium import webdriver as appium_webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions
from utils.logger import get_logger
from utils.config_manager import ConfigManager

# Initialize logger
logger = get_logger(__name__)

# Load configuration
config_manager = ConfigManager()

def pytest_addoption(parser):
    """Add command line options for pytest"""
    parser.addoption(
        "--env",
        action="store",
        default="dev",
        help="Environment to run tests against (dev, staging, prod)"
    )
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        help="Browser to run web tests (chrome, firefox, safari)"
    )
    parser.addoption(
        "--headless",
        action="store_true",
        help="Run browser in headless mode"
    )
    parser.addoption(
        "--mobile",
        action="store_true",
        help="Run mobile tests"
    )
    parser.addoption(
        "--platform",
        action="store",
        default="android",
        help="Mobile platform to run tests (android, ios)"
    )

@pytest.fixture(scope="session")
def test_config(request):
    """Get test configuration based on environment"""
    env = request.config.getoption("--env")
    config = config_manager.get_config()
    config['current_env'] = env
    config['browser_name'] = request.config.getoption("--browser")
    config['headless'] = request.config.getoption("--headless")
    config['mobile_enabled'] = request.config.getoption("--mobile")
    config['mobile_platform'] = request.config.getoption("--platform")
    return config

def _create_chrome_options(test_config):
    """Create Chrome options based on configuration"""
    chrome_options = Options()
    if test_config['headless']:
        chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    window_size = test_config['browser']['window_size']
    chrome_options.add_argument(f"--window-size={window_size['width']},{window_size['height']}")
    return chrome_options

@pytest.fixture(scope="function")
def web_driver(test_config):
    """Initialize web driver for web tests"""
    driver = None
    try:
        browser_name = test_config['browser_name']
        
        if browser_name.lower() == 'chrome':
            chrome_options = _create_chrome_options(test_config)
            driver = webdriver.Chrome(options=chrome_options)
        
        # Configure driver timeouts
        browser_config = test_config['browser']
        driver.implicitly_wait(browser_config['implicit_wait'])
        driver.set_page_load_timeout(browser_config['page_load_timeout'])
        
        logger.info(f"Web driver initialized: {browser_name}")
        yield driver
        
    except Exception as e:
        logger.error(f"Failed to initialize web driver: {str(e)}")
        raise
    finally:
        if driver:
            driver.quit()
            logger.info("Web driver closed")

def _get_mobile_platform(test_config, request):
    """Get mobile platform from test parameters or configuration"""
    if hasattr(request, 'param'):
        return request.param
    elif hasattr(request.node, 'callspec') and 'platform' in request.node.callspec.params:
        return request.node.callspec.params['platform']
    else:
        return test_config.get('mobile_platform', test_config['mobile'].get('default_platform', 'android'))

def _create_ios_options(mobile_config):
    """Create iOS mobile options"""
    options = XCUITestOptions()
    options.platform_name = mobile_config['platform_name']
    options.platform_version = mobile_config['platform_version']
    options.device_name = mobile_config['device_name']
    options.automation_name = mobile_config['automation_name']
    options.no_reset = False
    
    # Set app or bundle_id
    if 'app' in mobile_config:
        options.app = mobile_config['app']
    elif 'bundle_id' in mobile_config:
        options.bundle_id = mobile_config['bundle_id']
    
    # iOS specific capabilities
    ios_specific_caps = ['xcodeOrgId', 'xcodeSigningId', 'updatedWDABundleId', 'useNewWDA', 'wdaLocalPort']
    for cap in ios_specific_caps:
        if cap in mobile_config:
            setattr(options, cap.replace('Id', '_id').replace('WDA', '_wda').lower(), mobile_config[cap])
    
    return options

def _create_android_options(mobile_config):
    """Create Android mobile options"""
    options = UiAutomator2Options()
    options.platform_name = mobile_config['platform_name']
    options.platform_version = mobile_config['platform_version']
    options.device_name = mobile_config['device_name']
    options.app_package = mobile_config['app_package']
    options.app_activity = mobile_config['app_activity']
    options.automation_name = mobile_config['automation_name']
    options.no_reset = False
    return options

@pytest.fixture(scope="function")
def mobile_driver(test_config, request):
    """Initialize mobile driver for mobile tests"""
    if not test_config['mobile_enabled']:
        pytest.skip("Mobile tests not enabled")
    
    driver = None
    try:
        platform = _get_mobile_platform(test_config, request)
        
        # Get platform-specific configuration and create options
        if platform.lower() == 'ios':
            mobile_config = test_config['mobile']['ios']
            options = _create_ios_options(mobile_config)
        else:  # Default to Android
            mobile_config = test_config['mobile']['android']
            options = _create_android_options(mobile_config)
        
        # Add app path if provided
        env = test_config['current_env']
        app_path = test_config['environments'][env].get('mobile_app_path')
        if app_path and os.path.exists(app_path):
            options.app = app_path
        
        driver = appium_webdriver.Remote(mobile_config['appium_server'], options=options)
        
        logger.info(f"Mobile driver initialized for {platform} platform")
        yield driver
        
    except Exception as e:
        logger.error(f"Failed to initialize mobile driver: {str(e)}")
        raise
    finally:
        if driver:
            driver.quit()
            logger.info("Mobile driver closed")

@pytest.fixture(scope="function")
def api_session(test_config):
    """Initialize requests session for API tests"""
    import requests
    
    session = requests.Session()
    api_config = test_config['api']
    
    # Set default headers
    session.headers.update(api_config['headers'])
    
    # Set timeout
    session.timeout = api_config['timeout']
    
    logger.info("API session initialized")
    yield session
    
    session.close()
    logger.info("API session closed")

def _take_screenshot(driver, test_name):
    """Take screenshot on test failure"""
    try:
        screenshots_dir = "reports/screenshots"
        os.makedirs(screenshots_dir, exist_ok=True)
        
        screenshot_path = os.path.join(screenshots_dir, f"{test_name}_failure.png")
        driver.save_screenshot(screenshot_path)
        logger.info(f"Screenshot saved: {screenshot_path}")
    except Exception as e:
        logger.error(f"Failed to take screenshot: {str(e)}")

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test results for reporting"""
    outcome = yield
    rep = outcome.get_result()
    
    # Add extra information to the report
    if rep.when == "call":
        setattr(item, "rep_" + rep.when, rep)
        
        # Take screenshot on failure for web/mobile tests
        if rep.failed and hasattr(item, 'funcargs'):
            for driver_type in ['web_driver', 'mobile_driver']:
                if driver_type in item.funcargs:
                    _take_screenshot(item.funcargs[driver_type], item.name)
                    break

def pytest_configure(config):
    """Configure pytest with custom settings"""
    # Create reports directory
    directories = ["reports/html", "reports/allure-results", "logs"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    # Add custom markers
    markers = [
        "web: mark test as web test",
        "api: mark test as api test", 
        "mobile: mark test as mobile test",
        "android: mark test as android platform test",
        "ios: mark test as ios platform test",
        "smoke: mark test as smoke test",
        "regression: mark test as regression test",
        "critical: mark test as critical test",
        "slow: mark test as slow running test"
    ]
    for marker in markers:
        config.addinivalue_line("markers", marker)