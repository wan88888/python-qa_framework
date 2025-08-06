import pytest
import json
from typing import Dict, Any
from pages.api.jsonplaceholder_api import JSONPlaceholderPostsAPI, JSONPlaceholderUsersAPI, JSONPlaceholderCommentsAPI
from utils.logger import log_test_start, log_test_end, log_step
from utils.data_loader import DataLoader
from utils.helpers import retry_on_failure

@pytest.mark.api
@pytest.mark.smoke
class TestJSONPlaceholderPosts:
    """JSONPlaceholder Posts API测试"""
    
    def setup_method(self, method):
        """测试方法前置操作"""
        log_test_start(method.__name__)
        self.data_loader = DataLoader()
    
    def teardown_method(self, method):
        """测试方法后置操作"""
        log_test_end(method.__name__, "PASSED", 0.0)
    
    def test_get_all_posts(self, api_session, test_config):
        """测试获取所有文章"""
        # 获取API基础URL
        base_url = test_config['environments'][test_config['current_env']].get('api_url', 'https://jsonplaceholder.typicode.com')
        
        # 创建API对象
        posts_api = JSONPlaceholderPostsAPI(base_url, api_session)
        
        # 发送请求
        log_step("获取所有文章")
        response = posts_api.get_all_posts()
        
        # 验证响应
        assert posts_api.validate_response_status(response, 200), "Should return 200 status"
        
        # 验证响应时间
        assert posts_api.validate_response_time(response, 5.0), "Response should be within 5 seconds"
        
        # 验证响应数据
        posts = response.json()
        assert isinstance(posts, list), "Response should be a list"
        assert len(posts) > 0, "Should have posts"
        
        # 验证第一个文章的结构
        first_post = posts[0]
        required_fields = ['id', 'title', 'body', 'userId']
        for field in required_fields:
            assert field in first_post, f"Post should have {field} field"
    
    def test_get_post_by_id(self, api_session, test_config):
        """测试根据ID获取文章"""
        base_url = test_config['environments'][test_config['current_env']].get('api_url', 'https://jsonplaceholder.typicode.com')
        posts_api = JSONPlaceholderPostsAPI(base_url, api_session)
        
        post_id = 1
        log_step(f"获取文章ID: {post_id}")
        response = posts_api.get_post_by_id(post_id)
        
        # 验证响应
        assert posts_api.validate_response_status(response, 200)
        
        # 验证文章数据
        post = response.json()
        assert post['id'] == post_id, f"Post ID should be {post_id}"
        assert 'title' in post, "Post should have title"
        assert 'body' in post, "Post should have body"
        assert 'userId' in post, "Post should have userId"
    

    
    def test_create_post(self, api_session, test_config):
        """测试创建文章"""
        base_url = test_config['environments'][test_config['current_env']].get('api_url', 'https://jsonplaceholder.typicode.com')
        posts_api = JSONPlaceholderPostsAPI(base_url, api_session)
        
        # 生成测试数据
        test_data = self.data_loader.generate_test_data_set('product', count=1)[0]
        title = test_data.get('name', 'Test Post Title')
        body = test_data.get('description', 'Test post body content')
        user_id = 1
        
        log_step(f"创建文章: {title}")
        response = posts_api.create_post(title, body, user_id)
        
        # 验证响应
        assert posts_api.validate_response_status(response, 201), "Should return 201 for created post"
        
        # 验证创建的文章数据
        created_post = response.json()
        assert created_post['title'] == title, "Created post should have correct title"
        assert created_post['body'] == body, "Created post should have correct body"
        assert created_post['userId'] == user_id, "Created post should have correct userId"
        assert 'id' in created_post, "Created post should have an ID"
    
    def test_update_post(self, api_session, test_config):
        """测试更新文章"""
        base_url = test_config['environments'][test_config['current_env']].get('api_url', 'https://jsonplaceholder.typicode.com')
        posts_api = JSONPlaceholderPostsAPI(base_url, api_session)
        
        post_id = 1
        updated_title = "Updated Test Title"
        updated_body = "Updated test body content"
        user_id = 1
        
        log_step(f"更新文章ID: {post_id}")
        response = posts_api.update_post(post_id, updated_title, updated_body, user_id)
        
        # 验证响应
        assert posts_api.validate_response_status(response, 200), "Should return 200 for updated post"
        
        # 验证更新的文章数据
        updated_post = response.json()
        assert updated_post['id'] == post_id, "Updated post should have correct ID"
        assert updated_post['title'] == updated_title, "Updated post should have new title"
        assert updated_post['body'] == updated_body, "Updated post should have new body"
    
    def test_delete_post(self, api_session, test_config):
        """测试删除文章"""
        base_url = test_config['environments'][test_config['current_env']].get('api_url', 'https://jsonplaceholder.typicode.com')
        posts_api = JSONPlaceholderPostsAPI(base_url, api_session)
        
        post_id = 1
        log_step(f"删除文章ID: {post_id}")
        response = posts_api.delete_post(post_id)
        
        # 验证响应
        assert posts_api.validate_response_status(response, 200), "Should return 200 for deleted post"