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

@pytest.fixture(scope="function")
def web_driver(test_config):
    """Initialize web driver for web tests"""
    driver = None
    try:
        browser_name = test_config['browser_name']
        headless = test_config['headless']
        
        if browser_name.lower() == 'chrome':
            chrome_options = Options()
            if headless:
                chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument(f"--window-size={test_config['browser']['window_size']['width']},{test_config['browser']['window_size']['height']}")
            
            # Use system installed ChromeDriver
            driver = webdriver.Chrome(options=chrome_options)
        
        driver.implicitly_wait(test_config['browser']['implicit_wait'])
        driver.set_page_load_timeout(test_config['browser']['page_load_timeout'])
        
        logger.info(f"Web driver initialized: {browser_name}")
        yield driver
        
    except Exception as e:
        logger.error(f"Failed to initialize web driver: {str(e)}")
        raise
    finally:
        if driver:
            driver.quit()
            logger.info("Web driver closed")

@pytest.fixture(scope="function")
def mobile_driver(test_config, request):
    """Initialize mobile driver for mobile tests"""
    if not test_config['mobile_enabled']:
        pytest.skip("Mobile tests not enabled")
    
    driver = None
    try:
        # Get platform from test parameter if available, otherwise from command line
        platform = None
        if hasattr(request, 'param'):
            platform = request.param
        elif hasattr(request.node, 'callspec') and 'platform' in request.node.callspec.params:
            platform = request.node.callspec.params['platform']
        else:
            platform = test_config.get('mobile_platform', test_config['mobile'].get('default_platform', 'android'))
        
        # Get platform-specific configuration
        if platform.lower() == 'ios':
            mobile_config = test_config['mobile']['ios']
            
            # Create XCUITestOptions for iOS
            options = XCUITestOptions()
            options.platform_name = mobile_config['platform_name']
            options.platform_version = mobile_config['platform_version']
            options.device_name = mobile_config['device_name']
            if 'app' in mobile_config:
                options.app = mobile_config['app']
            elif 'bundle_id' in mobile_config:
                options.bundle_id = mobile_config['bundle_id']
            options.automation_name = mobile_config['automation_name']
            options.no_reset = False
            
            # iOS specific capabilities
            if 'xcodeOrgId' in mobile_config:
                options.xcode_org_id = mobile_config['xcodeOrgId']
            if 'xcodeSigningId' in mobile_config:
                options.xcode_signing_id = mobile_config['xcodeSigningId']
            if 'updatedWDABundleId' in mobile_config:
                options.updated_wda_bundle_id = mobile_config['updatedWDABundleId']
            if 'useNewWDA' in mobile_config:
                options.use_new_wda = mobile_config['useNewWDA']
            if 'wdaLocalPort' in mobile_config:
                options.wda_local_port = mobile_config['wdaLocalPort']
                
        else:  # Default to Android
            mobile_config = test_config['mobile']['android']
            
            # Create UiAutomator2Options for Android
            options = UiAutomator2Options()
            options.platform_name = mobile_config['platform_name']
            options.platform_version = mobile_config['platform_version']
            options.device_name = mobile_config['device_name']
            options.app_package = mobile_config['app_package']
            options.app_activity = mobile_config['app_activity']
            options.automation_name = mobile_config['automation_name']
            options.no_reset = False
        
        # Add app path if provided
        env = test_config['current_env']
        app_path = test_config['environments'][env].get('mobile_app_path')
        if app_path and os.path.exists(app_path):
            options.app = app_path
        
        driver = appium_webdriver.Remote(
            mobile_config['appium_server'],
            options=options
        )
        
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

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test results for reporting"""
    outcome = yield
    rep = outcome.get_result()
    
    # Add extra information to the report
    if rep.when == "call":
        setattr(item, "rep_" + rep.when, rep)
        
        # Take screenshot on failure for web tests
        if rep.failed and hasattr(item, 'funcargs'):
            if 'web_driver' in item.funcargs:
                driver = item.funcargs['web_driver']
                _take_screenshot(driver, item.name)
            elif 'mobile_driver' in item.funcargs:
                driver = item.funcargs['mobile_driver']
                _take_screenshot(driver, item.name)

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

# Configure pytest-html plugin
def pytest_configure(config):
    """Configure pytest with custom settings"""
    # Create reports directory
    os.makedirs("reports/html", exist_ok=True)
    os.makedirs("reports/allure-results", exist_ok=True)
    os.makedirs("logs", exist_ok=True)

# Add custom markers
def pytest_configure(config):
    config.addinivalue_line("markers", "web: mark test as web test")
    config.addinivalue_line("markers", "api: mark test as api test")
    config.addinivalue_line("markers", "mobile: mark test as mobile test")
    config.addinivalue_line("markers", "android: mark test as android platform test")
    config.addinivalue_line("markers", "ios: mark test as ios platform test")
    config.addinivalue_line("markers", "smoke: mark test as smoke test")
    config.addinivalue_line("markers", "regression: mark test as regression test")
    config.addinivalue_line("markers", "critical: mark test as critical test")
    config.addinivalue_line("markers", "slow: mark test as slow running test")