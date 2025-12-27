"""
Flask example using config_genie.

Run with: python examples/flask_example.py
"""

from flask import Flask, jsonify
from config_genie import ConfigGenie


class FlaskConfig(ConfigGenie):
    """Flask application configuration."""
    secret_key: str = "change-me-in-production"
    database_url: str = "sqlite:///app.db"
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = 5000
    
    def _validate_port(self, value):
        """Validate port is in valid range."""
        if value < 1 or value > 65535:
            raise ValueError("Port must be between 1 and 65535")


# Load configuration
config = FlaskConfig(
    config_files=["config.yaml"],
    env_prefix="FLASK_"
)
config.load()

# Create Flask app
app = Flask(__name__)
app.config["SECRET_KEY"] = config.secret_key
app.config["SQLALCHEMY_DATABASE_URI"] = config.database_url
app.config["DEBUG"] = config.debug


@app.route("/")
def hello():
    """Root endpoint."""
    return jsonify({
        "message": "Hello from Flask",
        "host": config.host,
        "port": config.port,
        "debug": config.debug
    })


@app.route("/config")
def get_config():
    """Get configuration (debug only)."""
    if not config.debug:
        return jsonify({"error": "Not available in production"}), 403
    
    return jsonify({
        "secret_key": "***hidden***",
        "database_url": config.database_url,
        "host": config.host,
        "port": config.port
    })


if __name__ == "__main__":
    app.run(host=config.host, port=config.port, debug=config.debug)

