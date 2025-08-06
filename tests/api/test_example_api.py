import pytest
from pages.api.jsonplaceholder_api import JSONPlaceholderPostsAPI
from utils.logger import log_step
from tests.base_test import BaseTest

@pytest.mark.api
@pytest.mark.smoke
class TestJSONPlaceholderPosts(BaseTest):
    """JSONPlaceholder Posts API测试"""
    
    def test_get_all_posts(self, api_session, test_config):
        """测试获取所有文章"""
        base_url = self.get_base_url(test_config, 'api_url')
        posts_api = JSONPlaceholderPostsAPI(base_url, api_session)
        
        log_step("获取所有文章")
        response = posts_api.get_all_posts()
        
        # 验证响应
        self.assert_response_success(posts_api, response)
        
        # 验证响应数据
        posts = response.json()
        assert isinstance(posts, list), "Response should be a list"
        assert len(posts) > 0, "Should have posts"
        
        # 验证第一个文章的结构
        required_fields = ['id', 'title', 'body', 'userId']
        self.validate_required_fields(posts[0], required_fields, "Post")
    
    def test_get_post_by_id(self, api_session, test_config):
        """测试根据ID获取文章"""
        base_url = self.get_base_url(test_config, 'api_url')
        posts_api = JSONPlaceholderPostsAPI(base_url, api_session)
        
        post_id = 1
        log_step(f"获取文章ID: {post_id}")
        response = posts_api.get_post_by_id(post_id)
        
        # 验证响应
        self.assert_response_success(posts_api, response)
        
        # 验证文章数据
        post = response.json()
        assert post['id'] == post_id, f"Post ID should be {post_id}"
        required_fields = ['title', 'body', 'userId']
        self.validate_required_fields(post, required_fields, "Post")
    

    
    def test_create_post(self, api_session, test_config):
        """测试创建文章"""
        base_url = self.get_base_url(test_config, 'api_url')
        posts_api = JSONPlaceholderPostsAPI(base_url, api_session)
        
        # 生成测试数据
        test_data = self.data_loader.generate_test_data_set('product', count=1)[0]
        title = test_data.get('name', 'Test Post Title')
        body = test_data.get('description', 'Test post body content')
        user_id = 1
        
        log_step(f"创建文章: {title}")
        response = posts_api.create_post(title, body, user_id)
        
        # 验证响应
        self.assert_response_success(posts_api, response, 201)
        
        # 验证创建的文章数据
        created_post = response.json()
        expected_data = {'title': title, 'body': body, 'userId': user_id}
        for key, expected_value in expected_data.items():
            assert created_post[key] == expected_value, f"Created post should have correct {key}"
        assert 'id' in created_post, "Created post should have an ID"
    
    def test_update_post(self, api_session, test_config):
        """测试更新文章"""
        base_url = self.get_base_url(test_config, 'api_url')
        posts_api = JSONPlaceholderPostsAPI(base_url, api_session)
        
        post_id = 1
        updated_title = "Updated Test Title"
        updated_body = "Updated test body content"
        user_id = 1
        
        log_step(f"更新文章ID: {post_id}")
        response = posts_api.update_post(post_id, updated_title, updated_body, user_id)
        
        # 验证响应
        self.assert_response_success(posts_api, response)
        
        # 验证更新的文章数据
        updated_post = response.json()
        expected_data = {'id': post_id, 'title': updated_title, 'body': updated_body}
        for key, expected_value in expected_data.items():
            assert updated_post[key] == expected_value, f"Updated post should have correct {key}"
    
    def test_delete_post(self, api_session, test_config):
        """测试删除文章"""
        base_url = self.get_base_url(test_config, 'api_url')
        posts_api = JSONPlaceholderPostsAPI(base_url, api_session)
        
        post_id = 1
        log_step(f"删除文章ID: {post_id}")
        response = posts_api.delete_post(post_id)
        
        # 验证响应
        self.assert_response_success(posts_api, response)