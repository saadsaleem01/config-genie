"""
Example usage of config_genie.

This file demonstrates how to use config_genie in your applications.
"""

from config_genie import ConfigGenie


class AppConfig(ConfigGenie):
    """Example application configuration."""
    
    # Define configuration with type hints and defaults
    database_url: str = "sqlite:///app.db"
    port: int = 8000
    debug: bool = False
    allowed_hosts: list = ["localhost", "127.0.0.1"]
    log_level: str = "INFO"
    
    def _validate_port(self, value):
        """Validate that port is in valid range."""
        if value < 1 or value > 65535:
            raise ValueError("Port must be between 1 and 65535")
    
    def _validate_log_level(self, value):
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if value not in valid_levels:
            raise ValueError(f"Log level must be one of: {', '.join(valid_levels)}")


if __name__ == "__main__":
    # Create and load configuration
    # You can specify config files and environment prefix
    import os
    
    config_files = []
    if os.path.exists("config.yaml"):
        config_files.append("config.yaml")
    
    config = AppConfig(
        config_files=config_files if config_files else None,  # Optional: load from files
        env_prefix="APP_",              # Optional: environment variable prefix
        strict=True                     # Warn on unknown keys
    )
    
    # Load configuration (reads from files and environment)
    config.load()
    
    # Use the configuration
    print(f"Database URL: {config.database_url}")
    print(f"Port: {config.port}")
    print(f"Debug: {config.debug}")
    print(f"Allowed Hosts: {config.allowed_hosts}")
    print(f"Log Level: {config.log_level}")
    
    # Convert to dictionary
    print(f"\nConfig as dict: {config.to_dict()}")

