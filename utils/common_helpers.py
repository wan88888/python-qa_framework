import time
import string
import random
from datetime import datetime, timedelta
from typing import Any, Callable, Optional
from functools import wraps
from .logger import get_logger

logger = get_logger(__name__)

class DateTimeHelper:
    """日期时间工具助手类"""
    
    @staticmethod
    def get_current_timestamp(format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
        """获取当前时间戳"""
        return datetime.now().strftime(format_str)
    
    @staticmethod
    def get_future_date(days: int, format_str: str = "%Y-%m-%d") -> str:
        """获取未来日期"""
        future_date = datetime.now() + timedelta(days=days)
        return future_date.strftime(format_str)
    
    @staticmethod
    def get_past_date(days: int, format_str: str = "%Y-%m-%d") -> str:
        """获取过去日期"""
        past_date = datetime.now() - timedelta(days=days)
        return past_date.strftime(format_str)
    
    @staticmethod
    def parse_date(date_string: str, input_format: str = "%Y-%m-%d") -> datetime:
        """解析日期字符串"""
        return datetime.strptime(date_string, input_format)
    
    @staticmethod
    def format_date(date_obj: datetime, output_format: str = "%Y-%m-%d") -> str:
        """格式化日期对象"""
        return date_obj.strftime(output_format)
    
    @staticmethod
    def get_time_difference(start_time: datetime, end_time: datetime) -> timedelta:
        """计算时间差"""
        return end_time - start_time

class DataGeneratorHelper:
    """数据生成工具助手类"""
    
    @staticmethod
    def generate_random_string(length: int = 10, include_digits: bool = True, include_special: bool = False) -> str:
        """生成随机字符串"""
        characters = string.ascii_letters
        
        if include_digits:
            characters += string.digits
        
        if include_special:
            characters += "!@#$%^&*"
        
        return ''.join(random.choice(characters) for _ in range(length))
    
    @staticmethod
    def generate_random_email(domain: str = "example.com") -> str:
        """生成随机邮箱地址"""
        username = DataGeneratorHelper.generate_random_string(8, include_digits=True, include_special=False)
        return f"{username.lower()}@{domain}"
    
    @staticmethod
    def generate_random_phone(country_code: str = "+86") -> str:
        """生成随机电话号码"""
        phone_number = ''.join([str(random.randint(0, 9)) for _ in range(11)])
        return f"{country_code}{phone_number}"
    
    @staticmethod
    def generate_random_number(min_val: int = 1, max_val: int = 100) -> int:
        """生成随机数字"""
        return random.randint(min_val, max_val)
    
    @staticmethod
    def generate_random_choice(choices: list) -> Any:
        """从列表中随机选择一个元素"""
        return random.choice(choices)

class PerformanceHelper:
    """性能测量工具助手类"""
    
    @staticmethod
    def measure_execution_time(func: Callable) -> Callable:
        """测量函数执行时间的装饰器"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            execution_time = end_time - start_time
            logger.info(f"Function '{func.__name__}' executed in {execution_time:.4f} seconds")
            return result
        return wrapper
    
    @staticmethod
    def wait_with_timeout(condition_func: Callable, timeout: int = 30, poll_interval: float = 0.5) -> bool:
        """等待条件满足，带超时"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if condition_func():
                return True
            time.sleep(poll_interval)
        
        logger.warning(f"Condition not met within {timeout} seconds")
        return False
    
    @staticmethod
    def benchmark_function(func: Callable, iterations: int = 1, *args, **kwargs) -> dict:
        """基准测试函数性能"""
        execution_times = []
        
        for i in range(iterations):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            execution_times.append(end_time - start_time)
        
        avg_time = sum(execution_times) / len(execution_times)
        min_time = min(execution_times)
        max_time = max(execution_times)
        
        benchmark_result = {
            'function_name': func.__name__,
            'iterations': iterations,
            'average_time': avg_time,
            'min_time': min_time,
            'max_time': max_time,
            'total_time': sum(execution_times),
            'all_times': execution_times
        }
        
        logger.info(f"Benchmark results for '{func.__name__}': {benchmark_result}")
        return benchmark_result

class RetryHelper:
    """重试机制工具助手类"""
    
    @staticmethod
    def retry_on_failure(max_attempts: int = 3, delay: float = 1.0, exceptions: tuple = (Exception,)):
        """失败重试装饰器"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                last_exception = None
                
                for attempt in range(max_attempts):
                    try:
                        result = func(*args, **kwargs)
                        if attempt > 0:
                            logger.info(f"Function '{func.__name__}' succeeded on attempt {attempt + 1}")
                        return result
                    except exceptions as e:
                        last_exception = e
                        logger.warning(f"Attempt {attempt + 1} failed for '{func.__name__}': {str(e)}")
                        
                        if attempt < max_attempts - 1:
                            time.sleep(delay)
                        else:
                            logger.error(f"All {max_attempts} attempts failed for '{func.__name__}'")
                
                raise last_exception
            return wrapper
        return decorator
    
    @staticmethod
    def retry_with_backoff(max_attempts: int = 3, base_delay: float = 1.0, backoff_factor: float = 2.0, exceptions: tuple = (Exception,)):
        """带指数退避的重试装饰器"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                last_exception = None
                
                for attempt in range(max_attempts):
                    try:
                        result = func(*args, **kwargs)
                        if attempt > 0:
                            logger.info(f"Function '{func.__name__}' succeeded on attempt {attempt + 1}")
                        return result
                    except exceptions as e:
                        last_exception = e
                        logger.warning(f"Attempt {attempt + 1} failed for '{func.__name__}': {str(e)}")
                        
                        if attempt < max_attempts - 1:
                            delay = base_delay * (backoff_factor ** attempt)
                            logger.info(f"Waiting {delay:.2f} seconds before retry...")
                            time.sleep(delay)
                        else:
                            logger.error(f"All {max_attempts} attempts failed for '{func.__name__}'")
                
                raise last_exception
            return wrapper
        return decorator