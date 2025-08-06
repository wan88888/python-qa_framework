#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础测试类 - 减少测试代码重复
提供通用的测试方法和数据加载功能
"""

import time
from abc import ABC
from utils.logger import log_test_start, log_test_end
from utils.data_loader import DataLoader

class BaseTest(ABC):
    """基础测试类，提供通用的测试方法"""
    
    def setup_method(self, method):
        """测试方法前置操作"""
        self.test_start_time = time.time()
        log_test_start(method.__name__)
        self.data_loader = DataLoader()
    
    def teardown_method(self, method):
        """测试方法后置操作"""
        duration = time.time() - self.test_start_time
        log_test_end(method.__name__, "PASSED", duration)
    
    def get_base_url(self, test_config, url_type='web_url'):
        """获取基础URL"""
        return test_config['environments'][test_config['current_env']].get(
            url_type, 
            self._get_default_url(url_type)
        )
    
    def _get_default_url(self, url_type):
        """获取默认URL"""
        defaults = {
            'web_url': 'https://www.saucedemo.com',
            'api_url': 'https://jsonplaceholder.typicode.com'
        }
        return defaults.get(url_type, '')
    
    def assert_response_success(self, api_instance, response, expected_status=200):
        """通用API响应断言"""
        assert api_instance.validate_response_status(response, expected_status), \
            f"Should return {expected_status} status"
        assert api_instance.validate_response_time(response, 5.0), \
            "Response should be within 5 seconds"
    
    def validate_required_fields(self, data, required_fields, data_name="data"):
        """验证必需字段"""
        for field in required_fields:
            assert field in data, f"{data_name} should have {field} field"