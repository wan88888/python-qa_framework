from typing import Dict, Any
from pages.base_api import BaseAPI
from utils.logger import log_step


class JSONPlaceholderPostsAPI(BaseAPI):
    """JSONPlaceholder Posts API页面类"""
    
    @property
    def endpoint_path(self) -> str:
        return "/posts"
    
    def get_all_posts(self):
        """获取所有文章"""
        log_step("获取所有文章")
        return self.get()
    
    def get_post_by_id(self, post_id: int):
        """根据ID获取文章"""
        log_step(f"获取文章ID: {post_id}")
        return self.get(endpoint=f"/posts/{post_id}")
    
    def create_post(self, title: str, body: str, user_id: int):
        """创建新文章"""
        log_step(f"创建文章: {title}")
        data = {
            "title": title,
            "body": body,
            "userId": user_id
        }
        return self.post(json_data=data)
    
    def update_post(self, post_id: int, title: str, body: str, user_id: int):
        """更新文章"""
        log_step(f"更新文章ID: {post_id}")
        data = {
            "id": post_id,
            "title": title,
            "body": body,
            "userId": user_id
        }
        return self.put(endpoint=f"/posts/{post_id}", json_data=data)
    
    def delete_post(self, post_id: int):
        """删除文章"""
        log_step(f"删除文章ID: {post_id}")
        return self.delete(endpoint=f"/posts/{post_id}")


class JSONPlaceholderUsersAPI(BaseAPI):
    """JSONPlaceholder Users API页面类"""
    
    @property
    def endpoint_path(self) -> str:
        return "/users"
    
    def get_all_users(self):
        """获取所有用户"""
        log_step("获取所有用户")
        return self.get()
    
    def get_user_by_id(self, user_id: int):
        """根据ID获取用户"""
        log_step(f"获取用户ID: {user_id}")
        return self.get(endpoint=f"/users/{user_id}")
    
    def get_user_posts(self, user_id: int):
        """获取用户的所有文章"""
        log_step(f"获取用户{user_id}的所有文章")
        return self.get(endpoint=f"/users/{user_id}/posts")


class JSONPlaceholderCommentsAPI(BaseAPI):
    """JSONPlaceholder Comments API页面类"""
    
    @property
    def endpoint_path(self) -> str:
        return "/comments"
    
    def get_post_comments(self, post_id: int):
        """获取文章的评论"""
        log_step(f"获取文章{post_id}的评论")
        return self.get(query_params={"postId": post_id})
    
    def create_comment(self, post_id: int, name: str, email: str, body: str):
        """创建评论"""
        log_step(f"为文章{post_id}创建评论")
        data = {
            "postId": post_id,
            "name": name,
            "email": email,
            "body": body
        }
        return self.post(json_data=data)