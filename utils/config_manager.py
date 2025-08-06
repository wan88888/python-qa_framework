import os
import yaml
from typing import Dict, Any
from pathlib import Path

class ConfigManager:
    """Configuration manager for loading and managing test configurations"""
    
    def __init__(self, config_path: str = None):
        """
        Initialize ConfigManager
        
        Args:
            config_path (str): Path to configuration file. Defaults to config/config.yaml
        """
        if config_path is None:
            self.config_path = Path(__file__).parent.parent / "config" / "config.yaml"
        else:
            self.config_path = Path(config_path)
        
        self._config = None
        self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from YAML file"""
        try:
            if not self.config_path.exists():
                raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
            
            with open(self.config_path, 'r', encoding='utf-8') as file:
                self._config = yaml.safe_load(file)
            
            # Load environment variables if they exist
            self._load_env_variables()
            
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML configuration: {e}")
        except Exception as e:
            raise RuntimeError(f"Error loading configuration: {e}")
    
    def _load_env_variables(self) -> None:
        """Load environment variables and override config values"""
        env_mappings = {
            'WEB_URL': ['environments', 'dev', 'web_url'],
            'API_URL': ['environments', 'dev', 'api_url'],
            'BROWSER': ['browser', 'default'],
            'HEADLESS': ['browser', 'headless'],
            'APPIUM_SERVER': ['mobile', 'appium_server'],
            'PLATFORM_NAME': ['mobile', 'platform_name'],
            'DEVICE_NAME': ['mobile', 'device_name'],
            'APP_PACKAGE': ['mobile', 'app_package'],
            'APP_ACTIVITY': ['mobile', 'app_activity']
        }
        
        for env_var, config_path in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value:
                self._set_nested_value(self._config, config_path, env_value)
    
    def _set_nested_value(self, config: Dict, path: list, value: Any) -> None:
        """Set nested dictionary value using path list"""
        current = config
        for key in path[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        # Convert string boolean values
        if isinstance(value, str) and value.lower() in ['true', 'false']:
            value = value.lower() == 'true'
        
        current[path[-1]] = value
    
    def get_config(self) -> Dict[str, Any]:
        """Get the complete configuration dictionary"""
        return self._config.copy()
    
    def get_environment_config(self, env: str = 'dev') -> Dict[str, Any]:
        """Get configuration for specific environment"""
        environments = self._config.get('environments', {})
        if env not in environments:
            raise ValueError(f"Environment '{env}' not found in configuration")
        return environments[env]
    
    def get_browser_config(self) -> Dict[str, Any]:
        """Get browser configuration"""
        return self._config.get('browser', {})
    
    def get_mobile_config(self) -> Dict[str, Any]:
        """Get mobile configuration"""
        return self._config.get('mobile', {})
    
    def get_api_config(self) -> Dict[str, Any]:
        """Get API configuration"""
        return self._config.get('api', {})
    
    def get_test_data(self) -> Dict[str, Any]:
        """Get test data configuration"""
        return self._config.get('test_data', {})
    
    def get_reporting_config(self) -> Dict[str, Any]:
        """Get reporting configuration"""
        return self._config.get('reporting', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration"""
        return self._config.get('logging', {})
    
    def get_value(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        
        Args:
            key_path (str): Dot-separated path to the configuration value
            default: Default value if key not found
        
        Returns:
            Configuration value or default
        
        Example:
            config_manager.get_value('browser.default')  # Returns 'chrome'
            config_manager.get_value('environments.dev.web_url')  # Returns dev web URL
        """
        keys = key_path.split('.')
        current = self._config
        
        try:
            for key in keys:
                current = current[key]
            return current
        except (KeyError, TypeError):
            return default
    
    def set_value(self, key_path: str, value: Any) -> None:
        """
        Set configuration value using dot notation
        
        Args:
            key_path (str): Dot-separated path to the configuration value
            value: Value to set
        
        Example:
            config_manager.set_value('browser.headless', True)
        """
        keys = key_path.split('.')
        self._set_nested_value(self._config, keys, value)
    
    def reload_config(self) -> None:
        """Reload configuration from file"""
        self._load_config()
    
    def validate_config(self) -> bool:
        """
        Validate configuration structure
        
        Returns:
            bool: True if configuration is valid
        
        Raises:
            ValueError: If configuration is invalid
        """
        required_sections = ['environments', 'browser', 'mobile', 'api']
        
        for section in required_sections:
            if section not in self._config:
                raise ValueError(f"Missing required configuration section: {section}")
        
        # Validate environments
        environments = self._config.get('environments', {})
        if not environments:
            raise ValueError("No environments configured")
        
        for env_name, env_config in environments.items():
            required_env_keys = ['web_url', 'api_url']
            for key in required_env_keys:
                if key not in env_config:
                    raise ValueError(f"Missing required key '{key}' in environment '{env_name}'")
        
        return True
    
    def __str__(self) -> str:
        """String representation of configuration"""
        return f"ConfigManager(config_path={self.config_path})"
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return f"ConfigManager(config_path='{self.config_path}', sections={list(self._config.keys())})"