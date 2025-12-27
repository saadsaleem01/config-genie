"""Tests for config_genie.loader."""

import os
import json
import pytest
import tempfile
from config_genie.loader import ConfigLoader
from config_genie.exceptions import ConfigTypeError


class TestConfigLoader:
    """Test cases for ConfigLoader."""
    
    def test_load_json_file(self):
        """Test loading configuration from JSON file."""
        loader = ConfigLoader()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({"key1": "value1", "key2": 42}, f)
            temp_path = f.name
        
        try:
            config = loader.load_file(temp_path)
            assert config["key1"] == "value1"
            assert config["key2"] == 42
        finally:
            os.unlink(temp_path)
    
    def test_load_yaml_file(self):
        """Test loading configuration from YAML file."""
        pytest.importorskip("yaml")
        loader = ConfigLoader()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("key1: value1\nkey2: 42\n")
            temp_path = f.name
        
        try:
            config = loader.load_file(temp_path)
            assert config["key1"] == "value1"
            assert config["key2"] == 42
        finally:
            os.unlink(temp_path)
    
    def test_load_env_variables(self):
        """Test loading configuration from environment variables."""
        loader = ConfigLoader(env_prefix="TEST_")
        
        os.environ["TEST_KEY1"] = "value1"
        os.environ["TEST_KEY2"] = "42"
        os.environ["OTHER_KEY"] = "ignored"
        
        try:
            config = loader.load_env()
            assert config["key1"] == "value1"
            assert config["key2"] == "42"
            assert "other_key" not in config
        finally:
            os.environ.pop("TEST_KEY1", None)
            os.environ.pop("TEST_KEY2", None)
            os.environ.pop("OTHER_KEY", None)
    
    def test_convert_type_int(self):
        """Test type conversion to int."""
        loader = ConfigLoader()
        
        assert loader.convert_type("42", int) == 42
        assert loader.convert_type(42, int) == 42
        assert loader.convert_type("0", int) == 0
        assert loader.convert_type("-10", int) == -10
        
        with pytest.raises(ConfigTypeError):
            loader.convert_type("not_a_number", int)
    
    def test_convert_type_float(self):
        """Test type conversion to float."""
        loader = ConfigLoader()
        
        assert loader.convert_type("3.14", float) == 3.14
        assert loader.convert_type(3.14, float) == 3.14
        assert loader.convert_type("42", float) == 42.0
        
        with pytest.raises(ConfigTypeError):
            loader.convert_type("not_a_number", float)
    
    def test_convert_type_bool(self):
        """Test type conversion to bool."""
        loader = ConfigLoader()
        
        assert loader.convert_type("true", bool) is True
        assert loader.convert_type("True", bool) is True
        assert loader.convert_type("1", bool) is True
        assert loader.convert_type("yes", bool) is True
        assert loader.convert_type("on", bool) is True
        
        assert loader.convert_type("false", bool) is False
        assert loader.convert_type("False", bool) is False
        assert loader.convert_type("0", bool) is False
        assert loader.convert_type("no", bool) is False
        assert loader.convert_type("off", bool) is False
        
        with pytest.raises(ConfigTypeError):
            loader.convert_type("maybe", bool)
    
    def test_convert_type_list(self):
        """Test type conversion to list."""
        loader = ConfigLoader()
        
        # JSON array
        assert loader.convert_type('["a", "b", "c"]', list) == ["a", "b", "c"]
        
        # Comma-separated
        assert loader.convert_type("a,b,c", list) == ["a", "b", "c"]
        assert loader.convert_type("a, b, c", list) == ["a", "b", "c"]
        
        # Single value
        assert loader.convert_type("single", list) == ["single"]
        
        # Already a list
        assert loader.convert_type([1, 2, 3], list) == [1, 2, 3]
    
    def test_convert_type_str(self):
        """Test type conversion to str."""
        loader = ConfigLoader()
        
        assert loader.convert_type(42, str) == "42"
        assert loader.convert_type("hello", str) == "hello"
        assert loader.convert_type(3.14, str) == "3.14"
    
    def test_merge_configs(self):
        """Test merging multiple configurations."""
        loader = ConfigLoader()
        
        config1 = {"key1": "value1", "key2": "old"}
        config2 = {"key2": "new", "key3": "value3"}
        
        merged = loader.merge_configs(config1, config2)
        
        assert merged["key1"] == "value1"
        assert merged["key2"] == "new"  # Overridden
        assert merged["key3"] == "value3"
    
    def test_file_not_found(self):
        """Test error handling for missing file."""
        loader = ConfigLoader()
        
        with pytest.raises(FileNotFoundError):
            loader.load_file("/nonexistent/file.json")
    
    def test_unsupported_file_format(self):
        """Test error handling for unsupported file format."""
        loader = ConfigLoader()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("some content")
            temp_path = f.name
        
        try:
            with pytest.raises(ValueError, match="Unsupported file format"):
                loader.load_file(temp_path)
        finally:
            os.unlink(temp_path)

