"""Tests for config_genie.validators."""

import pytest
from config_genie.validators import (
    Validator,
    RangeValidator,
    ChoiceValidator,
    RequiredValidator
)


class TestRangeValidator:
    """Test cases for RangeValidator."""
    
    def test_min_value(self):
        """Test minimum value validation."""
        validator = RangeValidator(min_value=0)
        
        validator.validate(0)
        validator.validate(10)
        
        with pytest.raises(ValueError):
            validator.validate(-1)
    
    def test_max_value(self):
        """Test maximum value validation."""
        validator = RangeValidator(max_value=100)
        
        validator.validate(0)
        validator.validate(100)
        
        with pytest.raises(ValueError):
            validator.validate(101)
    
    def test_min_and_max(self):
        """Test both min and max validation."""
        validator = RangeValidator(min_value=0, max_value=100)
        
        validator.validate(0)
        validator.validate(50)
        validator.validate(100)
        
        with pytest.raises(ValueError):
            validator.validate(-1)
        
        with pytest.raises(ValueError):
            validator.validate(101)
    
    def test_float_values(self):
        """Test range validation with float values."""
        validator = RangeValidator(min_value=0.0, max_value=1.0)
        
        validator.validate(0.0)
        validator.validate(0.5)
        validator.validate(1.0)
        
        with pytest.raises(ValueError):
            validator.validate(-0.1)
        
        with pytest.raises(ValueError):
            validator.validate(1.1)


class TestChoiceValidator:
    """Test cases for ChoiceValidator."""
    
    def test_string_choices(self):
        """Test validation with string choices."""
        validator = ChoiceValidator(["red", "green", "blue"])
        
        validator.validate("red")
        validator.validate("green")
        validator.validate("blue")
        
        with pytest.raises(ValueError):
            validator.validate("yellow")
    
    def test_numeric_choices(self):
        """Test validation with numeric choices."""
        validator = ChoiceValidator([1, 2, 3])
        
        validator.validate(1)
        validator.validate(2)
        validator.validate(3)
        
        with pytest.raises(ValueError):
            validator.validate(4)


class TestRequiredValidator:
    """Test cases for RequiredValidator."""
    
    def test_none_value(self):
        """Test that None values are rejected."""
        validator = RequiredValidator()
        
        with pytest.raises(ValueError):
            validator.validate(None)
    
    def test_empty_string(self):
        """Test that empty strings are rejected."""
        validator = RequiredValidator()
        
        with pytest.raises(ValueError):
            validator.validate("")
        
        with pytest.raises(ValueError):
            validator.validate("   ")
    
    def test_empty_list(self):
        """Test that empty lists are rejected."""
        validator = RequiredValidator()
        
        with pytest.raises(ValueError):
            validator.validate([])
    
    def test_empty_dict(self):
        """Test that empty dicts are rejected."""
        validator = RequiredValidator()
        
        with pytest.raises(ValueError):
            validator.validate({})
    
    def test_valid_values(self):
        """Test that valid values pass."""
        validator = RequiredValidator()
        
        validator.validate("hello")
        validator.validate(42)
        validator.validate([1, 2, 3])
        validator.validate({"key": "value"})
        validator.validate(0)  # Zero is valid
        validator.validate(False)  # False is valid

