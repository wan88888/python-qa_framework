from abc import ABC, abstractmethod
import json
import time
from typing import Dict, Any, Optional, List, Union
import requests
from requests.auth import HTTPBasicAuth, HTTPDigestAuth
from requests_oauthlib import OAuth1, OAuth2Session
from jsonschema import validate, ValidationError
from utils.logger import get_logger, log_api_request, log_api_response
from utils.common_helpers import RetryHelper

class BaseAPI(ABC):
    """Base API class for all API endpoints"""
    
    def __init__(self, base_url: str, session: requests.Session = None):
        """
        Initialize base API
        
        Args:
            base_url (str): Base URL for the API
            session (requests.Session): Optional session object
        """
        self.base_url = base_url.rstrip('/')
        self.session = session or requests.Session()
        self.logger = get_logger(self.__class__.__name__)
        
        # Default headers
        self.default_headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Set default headers
        self.session.headers.update(self.default_headers)
        
        # Default timeout
        self.timeout = 30
        
        # Response storage for debugging
        self.last_response = None
        self.last_request = None
    
    @property
    @abstractmethod
    def endpoint_path(self) -> str:
        """API endpoint path - must be implemented by subclasses"""
        pass
    
    def set_authentication(self, auth_type: str, **kwargs) -> 'BaseAPI':
        """
        Set authentication for API requests
        
        Args:
            auth_type (str): Authentication type (basic, digest, bearer, oauth1, oauth2)
            **kwargs: Authentication parameters
        
        Returns:
            BaseAPI: Self for method chaining
        """
        if auth_type.lower() == 'basic':
            username = kwargs.get('username')
            password = kwargs.get('password')
            if username and password:
                self.session.auth = HTTPBasicAuth(username, password)
        
        elif auth_type.lower() == 'digest':
            username = kwargs.get('username')
            password = kwargs.get('password')
            if username and password:
                self.session.auth = HTTPDigestAuth(username, password)
        
        elif auth_type.lower() == 'bearer':
            token = kwargs.get('token')
            if token:
                self.session.headers['Authorization'] = f'Bearer {token}'
        
        elif auth_type.lower() == 'api_key':
            api_key = kwargs.get('api_key')
            header_name = kwargs.get('header_name', 'X-API-Key')
            if api_key:
                self.session.headers[header_name] = api_key
        
        elif auth_type.lower() == 'oauth1':
            client_key = kwargs.get('client_key')
            client_secret = kwargs.get('client_secret')
            resource_owner_key = kwargs.get('resource_owner_key')
            resource_owner_secret = kwargs.get('resource_owner_secret')
            
            if all([client_key, client_secret]):
                self.session.auth = OAuth1(
                    client_key, client_secret,
                    resource_owner_key, resource_owner_secret
                )
        
        else:
            raise ValueError(f"Unsupported authentication type: {auth_type}")
        
        self.logger.info(f"Authentication set: {auth_type}")
        return self
    
    def set_headers(self, headers: Dict[str, str]) -> 'BaseAPI':
        """
        Set custom headers
        
        Args:
            headers (Dict): Headers to set
        
        Returns:
            BaseAPI: Self for method chaining
        """
        self.session.headers.update(headers)
        self.logger.debug(f"Headers updated: {headers}")
        return self
    
    def set_timeout(self, timeout: int) -> 'BaseAPI':
        """
        Set request timeout
        
        Args:
            timeout (int): Timeout in seconds
        
        Returns:
            BaseAPI: Self for method chaining
        """
        self.timeout = timeout
        self.logger.debug(f"Timeout set to: {timeout}s")
        return self
    
    def build_url(self, endpoint: str = None, path_params: Dict[str, Any] = None) -> str:
        """
        Build complete URL
        
        Args:
            endpoint (str): Endpoint path (uses endpoint_path if None)
            path_params (Dict): Path parameters to substitute
        
        Returns:
            str: Complete URL
        """
        endpoint = endpoint or self.endpoint_path
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        # Substitute path parameters
        if path_params:
            for key, value in path_params.items():
                url = url.replace(f"{{{key}}}", str(value))
        
        return url
    
    @RetryHelper.retry_on_failure(max_attempts=3, delay=1.0, exceptions=(requests.RequestException,))
    def make_request(self, method: str, endpoint: str = None, 
                    path_params: Dict[str, Any] = None,
                    query_params: Dict[str, Any] = None,
                    data: Union[Dict, str] = None,
                    json_data: Dict[str, Any] = None,
                    files: Dict[str, Any] = None,
                    headers: Dict[str, str] = None,
                    timeout: int = None,
                    allow_redirects: bool = True,
                    verify_ssl: bool = True) -> requests.Response:
        """
        Make HTTP request
        
        Args:
            method (str): HTTP method
            endpoint (str): Endpoint path
            path_params (Dict): Path parameters
            query_params (Dict): Query parameters
            data (Union[Dict, str]): Request data
            json_data (Dict): JSON data
            files (Dict): Files to upload
            headers (Dict): Additional headers
            timeout (int): Request timeout
            allow_redirects (bool): Allow redirects
            verify_ssl (bool): Verify SSL certificates
        
        Returns:
            requests.Response: Response object
        """
        url = self.build_url(endpoint, path_params)
        
        # Prepare request parameters
        request_kwargs = {
            'timeout': timeout or self.timeout,
            'allow_redirects': allow_redirects,
            'verify': verify_ssl
        }
        
        # Add query parameters
        if query_params:
            request_kwargs['params'] = query_params
        
        # Add data
        if json_data is not None:
            request_kwargs['json'] = json_data
        elif data is not None:
            request_kwargs['data'] = data
        
        # Add files
        if files:
            request_kwargs['files'] = files
        
        # Add headers
        if headers:
            request_kwargs['headers'] = headers
        
        # Log request
        log_api_request(method, url, headers, json_data or data)
        
        # Make request
        start_time = time.time()
        try:
            response = self.session.request(method, url, **request_kwargs)
            response_time = time.time() - start_time
            
            # Store for debugging
            self.last_request = {
                'method': method,
                'url': url,
                'headers': dict(self.session.headers),
                'data': json_data or data,
                'params': query_params
            }
            self.last_response = response
            
            # Log response
            try:
                response_data = response.json() if response.content else None
            except json.JSONDecodeError:
                response_data = response.text[:200] if response.text else None
            
            log_api_response(response.status_code, response_time, response_data)
            
            self.logger.info(f"{method} {url} - {response.status_code} ({response_time:.3f}s)")
            return response
            
        except requests.RequestException as e:
            response_time = time.time() - start_time
            self.logger.error(f"{method} {url} - Request failed ({response_time:.3f}s): {str(e)}")
            raise
    
    def get(self, endpoint: str = None, **kwargs) -> requests.Response:
        """Make GET request"""
        return self.make_request('GET', endpoint, **kwargs)
    
    def post(self, endpoint: str = None, **kwargs) -> requests.Response:
        """Make POST request"""
        return self.make_request('POST', endpoint, **kwargs)
    
    def put(self, endpoint: str = None, **kwargs) -> requests.Response:
        """Make PUT request"""
        return self.make_request('PUT', endpoint, **kwargs)
    
    def patch(self, endpoint: str = None, **kwargs) -> requests.Response:
        """Make PATCH request"""
        return self.make_request('PATCH', endpoint, **kwargs)
    
    def delete(self, endpoint: str = None, **kwargs) -> requests.Response:
        """Make DELETE request"""
        return self.make_request('DELETE', endpoint, **kwargs)
    
    def head(self, endpoint: str = None, **kwargs) -> requests.Response:
        """Make HEAD request"""
        return self.make_request('HEAD', endpoint, **kwargs)
    
    def options(self, endpoint: str = None, **kwargs) -> requests.Response:
        """Make OPTIONS request"""
        return self.make_request('OPTIONS', endpoint, **kwargs)
    
    def validate_response_status(self, response: requests.Response, expected_status: Union[int, List[int]]) -> bool:
        """
        Validate response status code
        
        Args:
            response (requests.Response): Response object
            expected_status (Union[int, List[int]]): Expected status code(s)
        
        Returns:
            bool: True if status matches
        """
        if isinstance(expected_status, int):
            expected_status = [expected_status]
        
        if response.status_code in expected_status:
            self.logger.debug(f"Status validation passed: {response.status_code}")
            return True
        else:
            self.logger.error(f"Status validation failed. Expected: {expected_status}, Got: {response.status_code}")
            return False
    
    def validate_response_schema(self, response: requests.Response, schema: Dict[str, Any]) -> bool:
        """
        Validate response JSON schema
        
        Args:
            response (requests.Response): Response object
            schema (Dict): JSON schema
        
        Returns:
            bool: True if schema is valid
        """
        try:
            response_json = response.json()
            validate(instance=response_json, schema=schema)
            self.logger.debug("Schema validation passed")
            return True
        except ValidationError as e:
            self.logger.error(f"Schema validation failed: {str(e)}")
            return False
        except json.JSONDecodeError:
            self.logger.error("Response is not valid JSON")
            return False
    
    def validate_response_time(self, response: requests.Response, max_time: float) -> bool:
        """
        Validate response time
        
        Args:
            response (requests.Response): Response object
            max_time (float): Maximum allowed response time in seconds
        
        Returns:
            bool: True if response time is acceptable
        """
        response_time = response.elapsed.total_seconds()
        
        if response_time <= max_time:
            self.logger.debug(f"Response time validation passed: {response_time:.3f}s <= {max_time}s")
            return True
        else:
            self.logger.warning(f"Response time validation failed: {response_time:.3f}s > {max_time}s")
            return False
    
    def extract_json_value(self, response: requests.Response, json_path: str) -> Any:
        """
        Extract value from JSON response using dot notation
        
        Args:
            response (requests.Response): Response object
            json_path (str): JSON path (e.g., 'data.user.name')
        
        Returns:
            Any: Extracted value or None
        """
        try:
            data = response.json()
            keys = json_path.split('.')
            
            for key in keys:
                if isinstance(data, dict) and key in data:
                    data = data[key]
                elif isinstance(data, list) and key.isdigit():
                    index = int(key)
                    if 0 <= index < len(data):
                        data = data[index]
                    else:
                        return None
                else:
                    return None
            
            self.logger.debug(f"Extracted value from {json_path}: {data}")
            return data
            
        except (json.JSONDecodeError, KeyError, IndexError, TypeError) as e:
            self.logger.error(f"Failed to extract value from {json_path}: {str(e)}")
            return None
    
    def wait_for_condition(self, condition_func, timeout: int = 30, poll_interval: float = 1.0) -> bool:
        """
        Wait for a condition to be met
        
        Args:
            condition_func: Function that returns True when condition is met
            timeout (int): Timeout in seconds
            poll_interval (float): Polling interval in seconds
        
        Returns:
            bool: True if condition met within timeout
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                if condition_func():
                    self.logger.debug("Condition met")
                    return True
            except Exception as e:
                self.logger.debug(f"Condition check failed: {str(e)}")
            
            time.sleep(poll_interval)
        
        self.logger.warning(f"Condition not met within {timeout}s")
        return False
    
    def get_response_headers(self, response: requests.Response) -> Dict[str, str]:
        """
        Get response headers
        
        Args:
            response (requests.Response): Response object
        
        Returns:
            Dict: Response headers
        """
        return dict(response.headers)
    
    def get_response_cookies(self, response: requests.Response) -> Dict[str, str]:
        """
        Get response cookies
        
        Args:
            response (requests.Response): Response object
        
        Returns:
            Dict: Response cookies
        """
        return dict(response.cookies)
    
    def save_response_to_file(self, response: requests.Response, file_path: str) -> bool:
        """
        Save response content to file
        
        Args:
            response (requests.Response): Response object
            file_path (str): File path to save
        
        Returns:
            bool: True if saved successfully
        """
        try:
            with open(file_path, 'wb') as f:
                f.write(response.content)
            
            self.logger.info(f"Response saved to: {file_path}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to save response to {file_path}: {str(e)}")
            return False
    
    def get_request_info(self) -> Optional[Dict[str, Any]]:
        """
        Get last request information
        
        Returns:
            Dict: Request information or None
        """
        return self.last_request
    
    def get_response_info(self) -> Optional[Dict[str, Any]]:
        """
        Get last response information
        
        Returns:
            Dict: Response information or None
        """
        if self.last_response:
            return {
                'status_code': self.last_response.status_code,
                'headers': dict(self.last_response.headers),
                'cookies': dict(self.last_response.cookies),
                'url': self.last_response.url,
                'elapsed': self.last_response.elapsed.total_seconds(),
                'encoding': self.last_response.encoding,
                'content_length': len(self.last_response.content)
            }
        return None
    
    def close_session(self) -> None:
        """
        Close the session
        """
        if self.session:
            self.session.close()
            self.logger.info("API session closed")
    
    def __enter__(self) -> 'BaseAPI':
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit"""
        self.close_session()
    
    def __str__(self) -> str:
        """String representation"""
        return f"{self.__class__.__name__}(base_url={self.base_url})"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return f"{self.__class__.__name__}(base_url='{self.base_url}', endpoint='{self.endpoint_path}')"