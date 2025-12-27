"""
config_genie - A powerful configuration management library for Python applications.

Simplifies loading and validating configuration from environment variables,
YAML files, and JSON files with automatic type conversion and validation.
"""

from .loader import ConfigLoader
from .validators import Validator, RangeValidator, ChoiceValidator
from .exceptions import (
    ConfigGenieError,
    ConfigValidationError,
    ConfigMissingError,
    ConfigTypeError,
)

__version__ = "0.1.0"
__all__ = [
    "ConfigGenie",
    "ConfigLoader",
    "Validator",
    "RangeValidator",
    "ChoiceValidator",
    "ConfigGenieError",
    "ConfigValidationError",
    "ConfigMissingError",
    "ConfigTypeError",
]


class ConfigGenie:
    """
    Base class for configuration management.
    
    Subclass this class and define typed attributes with default values
    or validators to create a validated configuration class.
    
    Example:
        class AppConfig(ConfigGenie):
            database_url: str = "sqlite:///app.db"
            port: int = 8000
            debug: bool = False
            
            def __init__(self):
                super().__init__()
                self.load()
    """
    
    def __init__(self, config_files=None, env_prefix=None, strict=True):
        """
        Initialize ConfigGenie.
        
        Args:
            config_files: List of config file paths (YAML or JSON).
                         Loaded in order, later files override earlier ones.
            env_prefix: Prefix for environment variables (e.g., "APP_").
                       If None, uses class name in uppercase.
            strict: If True, warns on unknown config keys.
        """
        self._loader = ConfigLoader(env_prefix=env_prefix or self._get_default_prefix())
        self._config_files = config_files or []
        self._strict = strict
        self._loaded_config = {}
        self._used_keys = set()
        
        # Initialize default values from class attributes
        self._init_defaults()
        
    def _get_default_prefix(self):
        """Get default environment variable prefix from class name."""
        class_name = self.__class__.__name__
        # Convert CamelCase to UPPER_SNAKE_CASE
        import re
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', class_name)
        prefix = re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).upper()
        return f"{prefix}_"
    
    def _init_defaults(self):
        """Initialize instance attributes from class defaults."""
        from typing import get_type_hints
        
        type_hints = get_type_hints(self.__class__)
        for attr_name in type_hints.keys():
            if not hasattr(self, attr_name):
                # Get default from class
                default_value = getattr(self.__class__, attr_name, None)
                if default_value is not None:
                    # Copy the default value to instance
                    setattr(self, attr_name, default_value)
    
    def load(self):
        """Load configuration from all sources and validate."""
        # Load from files first (earlier files have lower precedence)
        config = {}
        for config_file in self._config_files:
            file_config = self._loader.load_file(config_file)
            config.update(file_config)
        
        # Load from environment (highest precedence)
        env_config = self._loader.load_env()
        config.update(env_config)
        
        # Apply configuration to this instance
        self._apply_config(config)
        self._loaded_config = config
        
        # Validate and check for unused keys
        self._validate()
        if self._strict:
            self._check_unused_keys()
    
    def _apply_config(self, config):
        """Apply configuration values to instance attributes."""
        from typing import get_type_hints
        
        # Get type hints for this class
        type_hints = get_type_hints(self.__class__)
        
        # Apply config values (override defaults)
        for key, value in config.items():
            if hasattr(self.__class__, key) or key in type_hints:
                # Get expected type
                expected_type = type_hints.get(key, type(value))
                
                # Convert type if needed
                converted_value = self._loader.convert_type(value, expected_type)
                setattr(self, key, converted_value)
                self._used_keys.add(key)
            elif self._strict:
                import warnings
                warnings.warn(
                    f"Unknown configuration key: {key}",
                    UserWarning,
                    stacklevel=2
                )
    
    def _validate(self):
        """Validate configuration using validators."""
        from .validators import Validator
        
        for attr_name in dir(self):
            if attr_name.startswith('_'):
                continue
            
            attr_value = getattr(self, attr_name, None)
            
            # Check if it's a validator
            if isinstance(attr_value, Validator):
                # Validator should be set as a class attribute
                # The actual value should be in _loaded_config
                continue
            
            # Check for validator methods
            validator_method = f"_validate_{attr_name}"
            if hasattr(self, validator_method):
                validator_func = getattr(self, validator_method)
                try:
                    validator_func(getattr(self, attr_name))
                except Exception as e:
                    from .exceptions import ConfigValidationError
                    raise ConfigValidationError(
                        f"Validation failed for '{attr_name}': {str(e)}"
                    ) from e
    
    def _check_unused_keys(self):
        """Check for unused configuration keys."""
        import warnings
        
        unused_keys = set(self._loaded_config.keys()) - self._used_keys
        if unused_keys:
            warnings.warn(
                f"Unused configuration keys: {', '.join(sorted(unused_keys))}",
                UserWarning,
                stacklevel=2
            )
    
    def to_dict(self):
        """Convert configuration to dictionary."""
        result = {}
        for key in dir(self):
            if key.startswith('_'):
                continue
            value = getattr(self, key)
            if not callable(value) and not isinstance(value, type):
                result[key] = value
        return result
    
    def __repr__(self):
        """String representation of configuration."""
        attrs = []
        for key, value in self.to_dict().items():
            attrs.append(f"{key}={value!r}")
        return f"{self.__class__.__name__}({', '.join(attrs)})"

