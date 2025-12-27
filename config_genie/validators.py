"""Validators for configuration values."""


class Validator:
    """Base validator class."""
    
    def __init__(self, error_message=None):
        self.error_message = error_message or "Validation failed"
    
    def validate(self, value):
        """
        Validate a value.
        
        Args:
            value: The value to validate
            
        Raises:
            ValueError: If validation fails
        """
        raise NotImplementedError("Subclasses must implement validate method")
    
    def __call__(self, value):
        """Allow validator to be called as a function."""
        return self.validate(value)


class RangeValidator(Validator):
    """Validator for numeric ranges."""
    
    def __init__(self, min_value=None, max_value=None, error_message=None):
        super().__init__(error_message)
        self.min_value = min_value
        self.max_value = max_value
        
        if error_message is None:
            parts = []
            if min_value is not None:
                parts.append(f"min={min_value}")
            if max_value is not None:
                parts.append(f"max={max_value}")
            self.error_message = f"Value must be in range [{', '.join(parts)}]"
    
    def validate(self, value):
        """Validate that value is within the specified range."""
        if self.min_value is not None and value < self.min_value:
            raise ValueError(f"{self.error_message} (got {value})")
        if self.max_value is not None and value > self.max_value:
            raise ValueError(f"{self.error_message} (got {value})")
        return True


class ChoiceValidator(Validator):
    """Validator for value choices."""
    
    def __init__(self, choices, error_message=None):
        super().__init__(error_message)
        self.choices = choices
        if error_message is None:
            self.error_message = f"Value must be one of: {', '.join(map(str, choices))}"
    
    def validate(self, value):
        """Validate that value is one of the allowed choices."""
        if value not in self.choices:
            raise ValueError(f"{self.error_message} (got {value})")
        return True


class RequiredValidator(Validator):
    """Validator that ensures a value is not None or empty."""
    
    def __init__(self, error_message=None):
        super().__init__(error_message or "Value is required and cannot be empty")
    
    def validate(self, value):
        """Validate that value is not None or empty."""
        if value is None:
            raise ValueError(self.error_message)
        if isinstance(value, str) and not value.strip():
            raise ValueError(self.error_message)
        if isinstance(value, (list, dict)) and len(value) == 0:
            raise ValueError(self.error_message)
        return True

