"""API页面对象模块"""

from .jsonplaceholder_api import (
    JSONPlaceholderPostsAPI,
    JSONPlaceholderUsersAPI,
    JSONPlaceholderCommentsAPI
)

__all__ = [
    'JSONPlaceholderPostsAPI',
    'JSONPlaceholderUsersAPI', 
    'JSONPlaceholderCommentsAPI'
]