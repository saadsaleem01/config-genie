"""Tests for config_genie.ConfigGenie."""

import os
import json
import pytest
import tempfile
import warnings
from config_genie import ConfigGenie
from config_genie.exceptions import ConfigValidationError


class TestConfigGenie:
    """Test cases for ConfigGenie."""
    
    def test_simple_config(self):
        """Test simple configuration with defaults."""
        class AppConfig(ConfigGenie):
            database_url: str = "sqlite:///app.db"
            port: int = 8000
            debug: bool = False
        
        config = AppConfig()
        config.load()
        
        assert config.database_url == "sqlite:///app.db"
        assert config.port == 8000
        assert config.debug is False
    
    def test_config_from_env(self):
        """Test loading configuration from environment variables."""
        class AppConfig(ConfigGenie):
            database_url: str = "sqlite:///app.db"
            port: int = 8000
        
        os.environ["APP_CONFIG_PORT"] = "9000"
        os.environ["APP_CONFIG_DATABASE_URL"] = "postgresql://localhost/db"
        
        try:
            config = AppConfig(env_prefix="APP_CONFIG_")
            config.load()
            
            assert config.port == 9000
            assert config.database_url == "postgresql://localhost/db"
        finally:
            os.environ.pop("APP_CONFIG_PORT", None)
            os.environ.pop("APP_CONFIG_DATABASE_URL", None)
    
    def test_config_from_file(self):
        """Test loading configuration from file."""
        class AppConfig(ConfigGenie):
            database_url: str = "sqlite:///app.db"
            port: int = 8000
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"port": 9000, "database_url": "postgresql://localhost/db"}, f)
            temp_path = f.name
        
        try:
            config = AppConfig(config_files=[temp_path])
            config.load()
            
            assert config.port == 9000
            assert config.database_url == "postgresql://localhost/db"
        finally:
            os.unlink(temp_path)
    
    def test_config_precedence(self):
        """Test that environment variables override file config."""
        class AppConfig(ConfigGenie):
            port: int = 8000
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"port": 9000}, f)
            temp_path = f.name
        
        os.environ["APP_CONFIG_PORT"] = "7000"
        
        try:
            config = AppConfig(
                config_files=[temp_path],
                env_prefix="APP_CONFIG_"
            )
            config.load()
            
            # Environment should override file
            assert config.port == 7000
        finally:
            os.unlink(temp_path)
            os.environ.pop("APP_CONFIG_PORT", None)
    
    def test_type_conversion(self):
        """Test automatic type conversion."""
        class AppConfig(ConfigGenie):
            port: int = 8000
            debug: bool = False
            ratio: float = 0.5
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({
                "port": "9000",  # String to int
                "debug": "true",  # String to bool
                "ratio": "3.14"   # String to float
            }, f)
            temp_path = f.name
        
        try:
            config = AppConfig(config_files=[temp_path])
            config.load()
            
            assert config.port == 9000
            assert isinstance(config.port, int)
            assert config.debug is True
            assert isinstance(config.debug, bool)
            assert config.ratio == 3.14
            assert isinstance(config.ratio, float)
        finally:
            os.unlink(temp_path)
    
    def test_unknown_key_warning(self):
        """Test warning for unknown configuration keys."""
        class AppConfig(ConfigGenie):
            port: int = 8000
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"port": 9000, "unknown_key": "value"}, f)
            temp_path = f.name
        
        try:
            config = AppConfig(config_files=[temp_path], strict=True)
            
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                config.load()
                
                # Should warn about unknown key
                assert len(w) > 0
                assert "unknown_key" in str(w[0].message).lower()
        finally:
            os.unlink(temp_path)
    
    def test_custom_validation(self):
        """Test custom validation methods."""
        class AppConfig(ConfigGenie):
            port: int = 8000
            
            def _validate_port(self, value):
                if value < 1 or value > 65535:
                    raise ValueError("Port must be between 1 and 65535")
        
        config = AppConfig()
        config.port = 9000
        config.load()  # Should pass
        
        config.port = 70000
        with pytest.raises(ConfigValidationError):
            config.load()
    
    def test_to_dict(self):
        """Test converting config to dictionary."""
        class AppConfig(ConfigGenie):
            port: int = 8000
            debug: bool = False
        
        config = AppConfig()
        config.load()
        
        config_dict = config.to_dict()
        assert config_dict["port"] == 8000
        assert config_dict["debug"] is False
    
    def test_repr(self):
        """Test string representation."""
        class AppConfig(ConfigGenie):
            port: int = 8000
            debug: bool = False
        
        config = AppConfig()
        config.load()
        
        repr_str = repr(config)
        assert "AppConfig" in repr_str
        assert "port" in repr_str
        assert "debug" in repr_str

