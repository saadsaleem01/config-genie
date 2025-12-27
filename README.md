# config_genie

A powerful configuration management library for Python applications that simplifies loading and validating configuration from environment variables, YAML files, and JSON files.

## Features

- ✅ **Multiple Sources**: Load from environment variables, YAML files, and JSON files
- ✅ **Automatic Type Conversion**: Converts strings to int, bool, float, list automatically
- ✅ **Validation**: Validate required fields and custom constraints
- ✅ **Clear Error Messages**: Helpful error messages for missing or invalid config
- ✅ **Warnings**: Warns on unknown or unused configuration keys
- ✅ **Framework Agnostic**: Works with FastAPI, Django, Flask, and CLI apps
- ✅ **CLI Tool**: Validate and display configuration from the command line

## Installation

```bash
pip install config-genie
```

For YAML support:

```bash
pip install config-genie[yaml]
```

## Quick Start

### Basic Usage

```python
from config_genie import ConfigGenie

class AppConfig(ConfigGenie):
    database_url: str = "sqlite:///app.db"
    port: int = 8000
    debug: bool = False
    allowed_hosts: list = ["localhost"]

# Initialize and load configuration
config = AppConfig()
config.load()

print(config.database_url)  # sqlite:///app.db
print(config.port)          # 8000
print(config.debug)         # False
```

### Loading from Files

```python
from config_genie import ConfigGenie

class AppConfig(ConfigGenie):
    database_url: str = "sqlite:///app.db"
    port: int = 8000
    debug: bool = False

# Load from YAML or JSON files
config = AppConfig(config_files=["config.yaml", "config.local.json"])
config.load()
```

**config.yaml:**
```yaml
database_url: postgresql://localhost/mydb
port: 9000
debug: true
```

**config.local.json:**
```json
{
  "port": 8000,
  "debug": false
}
```

Files are loaded in order, with later files overriding earlier ones. In this example, `port` will be `8000` (from `config.local.json`) and `debug` will be `false`.

### Environment Variables

```python
from config_genie import ConfigGenie

class AppConfig(ConfigGenie):
    database_url: str = "sqlite:///app.db"
    port: int = 8000
    debug: bool = False

# Load from environment variables with prefix
config = AppConfig(env_prefix="APP_")
config.load()
```

Environment variables override file configuration. Set them like:

```bash
export APP_DATABASE_URL=postgresql://localhost/mydb
export APP_PORT=9000
export APP_DEBUG=true
```

### Precedence Order

Configuration is loaded in the following order (later sources override earlier ones):

1. Default values (in class definition)
2. Configuration files (in the order specified)
3. Environment variables

## Advanced Usage

### Custom Validation

Add validation methods to your config class:

```python
from config_genie import ConfigGenie

class AppConfig(ConfigGenie):
    port: int = 8000
    email: str = ""
    
    def _validate_port(self, value):
        if value < 1 or value > 65535:
            raise ValueError("Port must be between 1 and 65535")
    
    def _validate_email(self, value):
        if value and "@" not in value:
            raise ValueError("Invalid email address")
```

### Using Validators

```python
from config_genie import ConfigGenie, RangeValidator, ChoiceValidator

class AppConfig(ConfigGenie):
    port: int = 8000
    log_level: str = "INFO"
    
    def __init__(self):
        super().__init__()
        # Apply validators
        self._port_validator = RangeValidator(min_value=1, max_value=65535)
        self._log_level_validator = ChoiceValidator(["DEBUG", "INFO", "WARNING", "ERROR"])
        self.load()
    
    def _validate_port(self, value):
        self._port_validator.validate(value)
    
    def _validate_log_level(self, value):
        self._log_level_validator.validate(value)
```

### Type Conversion Examples

`config_genie` automatically converts string values to the appropriate types:

```python
class AppConfig(ConfigGenie):
    port: int = 8000
    debug: bool = False
    ratio: float = 0.5
    hosts: list = []

# These will be automatically converted:
# "9000" → 9000 (int)
# "true" → True (bool)
# "3.14" → 3.14 (float)
# "host1,host2,host3" → ["host1", "host2", "host3"] (list)
# '["a", "b"]' → ["a", "b"] (JSON array)
```

### FastAPI Integration

```python
from fastapi import FastAPI
from config_genie import ConfigGenie

class Settings(ConfigGenie):
    database_url: str = "sqlite:///app.db"
    api_key: str = ""
    port: int = 8000

settings = Settings(config_files=["config.yaml"])
settings.load()

app = FastAPI()

@app.get("/")
def read_root():
    return {"database": settings.database_url}
```

### Django Integration

```python
# settings.py
from config_genie import ConfigGenie

class DjangoConfig(ConfigGenie):
    secret_key: str = "django-insecure-change-me"
    debug: bool = False
    allowed_hosts: list = []
    database_url: str = "sqlite:///db.sqlite3"

config = DjangoConfig(
    config_files=["config.yaml"],
    env_prefix="DJANGO_"
)
config.load()

# Use in Django settings
SECRET_KEY = config.secret_key
DEBUG = config.debug
ALLOWED_HOSTS = config.allowed_hosts
```

### Flask Integration

```python
from flask import Flask
from config_genie import ConfigGenie

class FlaskConfig(ConfigGenie):
    secret_key: str = "change-me"
    database_url: str = "sqlite:///app.db"
    debug: bool = False

config = FlaskConfig(config_files=["config.yaml"])
config.load()

app = Flask(__name__)
app.config["SECRET_KEY"] = config.secret_key
app.config["SQLALCHEMY_DATABASE_URI"] = config.database_url
app.config["DEBUG"] = config.debug
```

### CLI Tool

Validate and display your configuration from the command line:

```bash
# Validate and display config
config-genie validate myapp.config:AppConfig --files config.yaml

# With environment prefix
config-genie validate myapp.config:AppConfig --files config.yaml --env-prefix APP_

# Output as JSON
config-genie validate myapp.config:AppConfig --format json

# Output as YAML
config-genie validate myapp.config:AppConfig --format yaml
```

## API Reference

### ConfigGenie

Base class for configuration management.

```python
class ConfigGenie:
    def __init__(
        self,
        config_files: Optional[List[str]] = None,
        env_prefix: Optional[str] = None,
        strict: bool = True
    ):
        """
        Initialize ConfigGenie.
        
        Args:
            config_files: List of config file paths (YAML or JSON)
            env_prefix: Prefix for environment variables
            strict: If True, warns on unknown config keys
        """
```

### ConfigLoader

Low-level loader for configuration files and environment variables.

```python
from config_genie.loader import ConfigLoader

loader = ConfigLoader(env_prefix="APP_")
config = loader.load_file("config.yaml")
env_config = loader.load_env()
```

### Validators

Built-in validators for common validation scenarios.

```python
from config_genie.validators import RangeValidator, ChoiceValidator, RequiredValidator

# Range validation
validator = RangeValidator(min_value=0, max_value=100)

# Choice validation
validator = ChoiceValidator(["red", "green", "blue"])

# Required validation
validator = RequiredValidator()
```

### Exceptions

```python
from config_genie.exceptions import (
    ConfigGenieError,           # Base exception
    ConfigValidationError,      # Validation failed
    ConfigMissingError,         # Required value missing
    ConfigTypeError,            # Type conversion failed
)
```

## Testing

Run tests with pytest:

```bash
pip install -e ".[dev]"
pytest
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License

## Examples

### Complete Example

```python
from config_genie import ConfigGenie

class DatabaseConfig(ConfigGenie):
    host: str = "localhost"
    port: int = 5432
    database: str = "mydb"
    username: str = "user"
    password: str = ""
    pool_size: int = 10
    
    def _validate_port(self, value):
        if value < 1 or value > 65535:
            raise ValueError("Port must be between 1 and 65535")
    
    def _validate_pool_size(self, value):
        if value < 1:
            raise ValueError("Pool size must be at least 1")

# Load configuration
db_config = DatabaseConfig(
    config_files=["config/database.yaml"],
    env_prefix="DB_"
)
db_config.load()

# Use in your application
connection_string = (
    f"postgresql://{db_config.username}:{db_config.password}"
    f"@{db_config.host}:{db_config.port}/{db_config.database}"
)
```

### Environment Variable Example

```bash
# .env file (use with python-dotenv or similar)
DB_HOST=production-db.example.com
DB_PORT=5432
DB_DATABASE=production_db
DB_USERNAME=admin
DB_PASSWORD=secret123
DB_POOL_SIZE=20
```

```python
import os
from dotenv import load_dotenv
from config_genie import ConfigGenie

load_dotenv()  # Load .env file

class DatabaseConfig(ConfigGenie):
    host: str = "localhost"
    port: int = 5432
    # ... rest of config

db_config = DatabaseConfig(env_prefix="DB_")
db_config.load()
```

