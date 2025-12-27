"""Custom exceptions for config_genie."""


class ConfigGenieError(Exception):
    """Base exception for all config_genie errors."""
    pass


class ConfigValidationError(ConfigGenieError):
    """Raised when configuration validation fails."""
    pass


class ConfigMissingError(ConfigGenieError):
    """Raised when a required configuration value is missing."""
    pass


class ConfigTypeError(ConfigGenieError):
    """Raised when a configuration value cannot be converted to the expected type."""
    pass

