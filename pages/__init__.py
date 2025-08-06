"""Page Object Model (POM) package for QA Framework"""

__version__ = "1.0.0"
__author__ = "QA Team"

# Import base page classes
from .base_web import BasePage
from .base_mobile import BaseMobilePage
from .base_api import BaseAPI

__all__ = [
    'BasePage',
    'BaseMobilePage', 
    'BaseAPI'
]