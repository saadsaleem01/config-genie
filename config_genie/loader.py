"""Configuration loader for environment variables, YAML, and JSON files."""

import os
import json
import re
from typing import Any, Dict, Optional, Type, Union
from .exceptions import ConfigTypeError, ConfigMissingError


class ConfigLoader:
    """Loads and merges configuration from multiple sources."""
    
    def __init__(self, env_prefix: str = ""):
        """
        Initialize the config loader.
        
        Args:
            env_prefix: Prefix for environment variables (e.g., "APP_")
        """
        self.env_prefix = env_prefix
    
    def load_file(self, file_path: str) -> Dict[str, Any]:
        """
        Load configuration from a YAML or JSON file.
        
        Args:
            file_path: Path to the configuration file
            
        Returns:
            Dictionary of configuration values
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file format is not supported
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Configuration file not found: {file_path}")
        
        with open(file_path, 'r') as f:
            if file_path.endswith('.yaml') or file_path.endswith('.yml'):
                try:
                    import yaml
                    return yaml.safe_load(f) or {}
                except ImportError:
                    raise ImportError(
                        "PyYAML is required for YAML support. "
                        "Install it with: pip install pyyaml"
                    )
            elif file_path.endswith('.json'):
                return json.load(f)
            else:
                raise ValueError(
                    f"Unsupported file format: {file_path}. "
                    "Supported formats: .yaml, .yml, .json"
                )
    
    def load_env(self) -> Dict[str, Any]:
        """
        Load configuration from environment variables.
        
        Environment variables with the prefix are loaded and converted
        to nested dictionaries based on underscores.
        
        Example:
            APP_DATABASE_URL -> {"database_url": "..."}
            APP_DATABASE_PORT -> {"database_port": "..."}
        
        Returns:
            Dictionary of configuration values
        """
        config = {}
        prefix_len = len(self.env_prefix)
        
        for key, value in os.environ.items():
            if key.startswith(self.env_prefix):
                # Remove prefix and convert to lowercase
                config_key = key[prefix_len:].lower()
                
                # Convert UPPER_SNAKE_CASE to nested dict if needed
                # For now, just convert to lowercase snake_case
                config[config_key] = value
        
        return config
    
    def convert_type(self, value: Any, target_type: Type) -> Any:
        """
        Convert a value to the target type.
        
        Supports conversion to: int, float, bool, list, str
        
        Args:
            value: The value to convert
            target_type: The target type
            
        Returns:
            Converted value
            
        Raises:
            ConfigTypeError: If conversion fails
        """
        # If already the correct type, return as-is
        if isinstance(value, target_type):
            return value
        
        # Handle None
        if value is None:
            return None
        
        # Handle Optional types
        import typing
        if hasattr(typing, 'get_origin') and typing.get_origin(target_type) is Union:
            args = typing.get_args(target_type)
            # Check if None is in the union (Optional)
            if type(None) in args:
                # Try the non-None type
                non_none_types = [t for t in args if t is not type(None)]
                if non_none_types:
                    return self.convert_type(value, non_none_types[0])
        
        # Convert to string first for parsing
        if not isinstance(value, str):
            # For non-string values, try direct conversion
            try:
                return target_type(value)
            except (ValueError, TypeError):
                raise ConfigTypeError(
                    f"Cannot convert {value!r} (type {type(value).__name__}) "
                    f"to {target_type.__name__}"
                )
        
        # String to type conversions
        value_str = str(value).strip()
        
        if target_type == bool:
            return self._str_to_bool(value_str)
        elif target_type == int:
            try:
                return int(value_str)
            except ValueError:
                raise ConfigTypeError(
                    f"Cannot convert {value!r} to int"
                )
        elif target_type == float:
            try:
                return float(value_str)
            except ValueError:
                raise ConfigTypeError(
                    f"Cannot convert {value!r} to float"
                )
        elif target_type == list:
            return self._str_to_list(value_str)
        elif target_type == str:
            return value_str
        else:
            # Try direct conversion
            try:
                return target_type(value)
            except (ValueError, TypeError):
                raise ConfigTypeError(
                    f"Cannot convert {value!r} to {target_type.__name__}"
                )
    
    def _str_to_bool(self, value: str) -> bool:
        """Convert string to boolean."""
        value_lower = value.lower()
        if value_lower in ('true', '1', 'yes', 'on', 'enabled'):
            return True
        elif value_lower in ('false', '0', 'no', 'off', 'disabled', ''):
            return False
        else:
            raise ConfigTypeError(
                f"Cannot convert {value!r} to bool. "
                "Use 'true'/'false', '1'/'0', 'yes'/'no', etc."
            )
    
    def _str_to_list(self, value: str) -> list:
        """Convert string to list."""
        # Try JSON parsing first
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return parsed
        except (json.JSONDecodeError, ValueError):
            pass
        
        # Try comma-separated values
        if ',' in value:
            return [item.strip() for item in value.split(',') if item.strip()]
        
        # Single value as list
        return [value] if value else []
    
    def merge_configs(self, *configs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Merge multiple configuration dictionaries.
        
        Later dictionaries override earlier ones.
        
        Args:
            *configs: Configuration dictionaries to merge
            
        Returns:
            Merged configuration dictionary
        """
        result = {}
        for config in configs:
            result.update(config)
        return result

