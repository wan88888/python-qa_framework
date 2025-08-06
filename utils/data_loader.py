import json
import csv
import yaml
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any, Union
from faker import Faker
import random
import string
from .logger import get_logger

logger = get_logger(__name__)

class DataLoader:
    """Data loader for managing test data from various sources"""
    
    def __init__(self, data_dir: str = "test_data"):
        """
        Initialize DataLoader
        
        Args:
            data_dir (str): Directory containing test data files
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.faker = Faker()
        self._cache = {}
    
    def load_json(self, file_path: str, use_cache: bool = True) -> Dict[str, Any]:
        """
        Load data from JSON file
        
        Args:
            file_path (str): Path to JSON file
            use_cache (bool): Whether to use cached data
        
        Returns:
            Dict containing JSON data
        """
        full_path = self.data_dir / file_path
        
        if use_cache and str(full_path) in self._cache:
            logger.debug(f"Loading cached JSON data: {file_path}")
            return self._cache[str(full_path)]
        
        try:
            with open(full_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            if use_cache:
                self._cache[str(full_path)] = data
            
            logger.info(f"Loaded JSON data from: {file_path}")
            return data
            
        except FileNotFoundError:
            logger.error(f"JSON file not found: {file_path}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON format in {file_path}: {e}")
            raise
    
    def load_yaml(self, file_path: str, use_cache: bool = True) -> Dict[str, Any]:
        """
        Load data from YAML file
        
        Args:
            file_path (str): Path to YAML file
            use_cache (bool): Whether to use cached data
        
        Returns:
            Dict containing YAML data
        """
        full_path = self.data_dir / file_path
        
        if use_cache and str(full_path) in self._cache:
            logger.debug(f"Loading cached YAML data: {file_path}")
            return self._cache[str(full_path)]
        
        try:
            with open(full_path, 'r', encoding='utf-8') as file:
                data = yaml.safe_load(file)
            
            if use_cache:
                self._cache[str(full_path)] = data
            
            logger.info(f"Loaded YAML data from: {file_path}")
            return data
            
        except FileNotFoundError:
            logger.error(f"YAML file not found: {file_path}")
            raise
        except yaml.YAMLError as e:
            logger.error(f"Invalid YAML format in {file_path}: {e}")
            raise
    
    def load_csv(self, file_path: str, use_cache: bool = True) -> List[Dict[str, Any]]:
        """
        Load data from CSV file
        
        Args:
            file_path (str): Path to CSV file
            use_cache (bool): Whether to use cached data
        
        Returns:
            List of dictionaries containing CSV data
        """
        full_path = self.data_dir / file_path
        
        if use_cache and str(full_path) in self._cache:
            logger.debug(f"Loading cached CSV data: {file_path}")
            return self._cache[str(full_path)]
        
        try:
            data = []
            with open(full_path, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                data = list(csv_reader)
            
            if use_cache:
                self._cache[str(full_path)] = data
            
            logger.info(f"Loaded CSV data from: {file_path} ({len(data)} rows)")
            return data
            
        except FileNotFoundError:
            logger.error(f"CSV file not found: {file_path}")
            raise
        except Exception as e:
            logger.error(f"Error reading CSV file {file_path}: {e}")
            raise
    
    def load_excel(self, file_path: str, sheet_name: str = None, use_cache: bool = True) -> List[Dict[str, Any]]:
        """
        Load data from Excel file
        
        Args:
            file_path (str): Path to Excel file
            sheet_name (str): Sheet name to load (default: first sheet)
            use_cache (bool): Whether to use cached data
        
        Returns:
            List of dictionaries containing Excel data
        """
        full_path = self.data_dir / file_path
        cache_key = f"{full_path}_{sheet_name or 'default'}"
        
        if use_cache and cache_key in self._cache:
            logger.debug(f"Loading cached Excel data: {file_path}")
            return self._cache[cache_key]
        
        try:
            df = pd.read_excel(full_path, sheet_name=sheet_name)
            # Convert DataFrame to list of dictionaries
            data = df.to_dict('records')
            
            if use_cache:
                self._cache[cache_key] = data
            
            logger.info(f"Loaded Excel data from: {file_path} ({len(data)} rows)")
            return data
            
        except FileNotFoundError:
            logger.error(f"Excel file not found: {file_path}")
            raise
        except Exception as e:
            logger.error(f"Error reading Excel file {file_path}: {e}")
            raise
    
    def save_json(self, data: Dict[str, Any], file_path: str) -> None:
        """
        Save data to JSON file
        
        Args:
            data (Dict): Data to save
            file_path (str): Path to save file
        """
        full_path = self.data_dir / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(full_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved JSON data to: {file_path}")
            
        except Exception as e:
            logger.error(f"Error saving JSON file {file_path}: {e}")
            raise
    
    def save_csv(self, data: List[Dict[str, Any]], file_path: str) -> None:
        """
        Save data to CSV file
        
        Args:
            data (List[Dict]): Data to save
            file_path (str): Path to save file
        """
        if not data:
            logger.warning("No data to save to CSV")
            return
        
        full_path = self.data_dir / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            fieldnames = data[0].keys()
            with open(full_path, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            
            logger.info(f"Saved CSV data to: {file_path} ({len(data)} rows)")
            
        except Exception as e:
            logger.error(f"Error saving CSV file {file_path}: {e}")
            raise
    
    def generate_test_user(self, **kwargs) -> Dict[str, str]:
        """
        Generate test user data
        
        Args:
            **kwargs: Override specific fields
        
        Returns:
            Dict containing user data
        """
        user_data = {
            'first_name': self.faker.first_name(),
            'last_name': self.faker.last_name(),
            'email': self.faker.email(),
            'phone': self.faker.phone_number(),
            'address': self.faker.address(),
            'city': self.faker.city(),
            'country': self.faker.country(),
            'postal_code': self.faker.postcode(),
            'username': self.faker.user_name(),
            'password': self.generate_password(),
            'date_of_birth': self.faker.date_of_birth().strftime('%Y-%m-%d'),
            'company': self.faker.company(),
            'job_title': self.faker.job()
        }
        
        # Override with provided kwargs
        user_data.update(kwargs)
        
        logger.debug(f"Generated test user: {user_data['username']}")
        return user_data
    
    def generate_password(self, length: int = 12, include_special: bool = True) -> str:
        """
        Generate random password
        
        Args:
            length (int): Password length
            include_special (bool): Include special characters
        
        Returns:
            str: Generated password
        """
        characters = string.ascii_letters + string.digits
        if include_special:
            characters += "!@#$%^&*"
        
        password = ''.join(random.choice(characters) for _ in range(length))
        return password
    
    def generate_test_data_set(self, data_type: str, count: int = 10, **kwargs) -> List[Dict[str, Any]]:
        """
        Generate multiple test data records
        
        Args:
            data_type (str): Type of data to generate (user, product, order)
            count (int): Number of records to generate
            **kwargs: Additional parameters
        
        Returns:
            List of generated data records
        """
        data_generators = {
            'user': self.generate_test_user,
            'product': self._generate_test_product,
            'order': self._generate_test_order
        }
        
        if data_type not in data_generators:
            raise ValueError(f"Unsupported data type: {data_type}")
        
        generator = data_generators[data_type]
        data_set = []
        
        for i in range(count):
            data = generator(**kwargs)
            data['id'] = i + 1
            data_set.append(data)
        
        logger.info(f"Generated {count} {data_type} records")
        return data_set
    
    def _generate_test_product(self, **kwargs) -> Dict[str, Any]:
        """Generate test product data"""
        product_data = {
            'name': self.faker.catch_phrase(),
            'description': self.faker.text(max_nb_chars=200),
            'price': round(random.uniform(10.0, 1000.0), 2),
            'category': random.choice(['Electronics', 'Clothing', 'Books', 'Home', 'Sports']),
            'brand': self.faker.company(),
            'sku': self.faker.bothify(text='SKU-####-????').upper(),
            'stock_quantity': random.randint(0, 100),
            'weight': round(random.uniform(0.1, 10.0), 2),
            'dimensions': f"{random.randint(10, 50)}x{random.randint(10, 50)}x{random.randint(5, 20)}",
            'color': self.faker.color_name(),
            'material': random.choice(['Plastic', 'Metal', 'Wood', 'Fabric', 'Glass'])
        }
        
        product_data.update(kwargs)
        return product_data
    
    def _generate_test_order(self, **kwargs) -> Dict[str, Any]:
        """Generate test order data"""
        order_data = {
            'order_number': self.faker.bothify(text='ORD-########').upper(),
            'customer_email': self.faker.email(),
            'order_date': self.faker.date_this_year().strftime('%Y-%m-%d'),
            'total_amount': round(random.uniform(20.0, 500.0), 2),
            'status': random.choice(['pending', 'processing', 'shipped', 'delivered', 'cancelled']),
            'payment_method': random.choice(['credit_card', 'debit_card', 'paypal', 'bank_transfer']),
            'shipping_address': self.faker.address(),
            'billing_address': self.faker.address(),
            'items_count': random.randint(1, 5),
            'discount_amount': round(random.uniform(0.0, 50.0), 2),
            'tax_amount': round(random.uniform(5.0, 25.0), 2),
            'shipping_cost': round(random.uniform(5.0, 15.0), 2)
        }
        
        order_data.update(kwargs)
        return order_data
    
    def get_random_data(self, data_list: List[Dict[str, Any]], count: int = 1) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Get random data from a list
        
        Args:
            data_list (List[Dict]): List of data records
            count (int): Number of records to return
        
        Returns:
            Single record if count=1, otherwise list of records
        """
        if not data_list:
            raise ValueError("Data list is empty")
        
        if count == 1:
            return random.choice(data_list)
        else:
            return random.sample(data_list, min(count, len(data_list)))
    
    def filter_data(self, data_list: List[Dict[str, Any]], filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Filter data based on criteria
        
        Args:
            data_list (List[Dict]): List of data records
            filters (Dict): Filter criteria
        
        Returns:
            Filtered list of records
        """
        filtered_data = []
        
        for record in data_list:
            match = True
            for key, value in filters.items():
                if key not in record or record[key] != value:
                    match = False
                    break
            
            if match:
                filtered_data.append(record)
        
        logger.debug(f"Filtered data: {len(filtered_data)} records match criteria")
        return filtered_data
    
    def clear_cache(self) -> None:
        """Clear data cache"""
        self._cache.clear()
        logger.info("Data cache cleared")
    
    def get_cache_info(self) -> Dict[str, int]:
        """Get cache information"""
        return {
            'cached_files': len(self._cache),
            'cache_keys': list(self._cache.keys())
        }