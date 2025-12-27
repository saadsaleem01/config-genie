"""
FastAPI example using config_genie.

Run with: uvicorn examples.fastapi_example:app --reload
"""

from fastapi import FastAPI, HTTPException
from config_genie import ConfigGenie


class Settings(ConfigGenie):
    """Application settings."""
    database_url: str = "sqlite:///./app.db"
    api_key: str = ""
    port: int = 8000
    debug: bool = False
    cors_origins: list = ["http://localhost:3000"]
    
    def _validate_api_key(self, value):
        """Validate API key is set in production."""
        if not value and not self.debug:
            raise ValueError("API key is required in production")


# Load configuration
settings = Settings(
    config_files=["config.yaml"],
    env_prefix="API_"
)
settings.load()

# Create FastAPI app
app = FastAPI(
    title="My API",
    debug=settings.debug
)


@app.get("/")
def read_root():
    """Root endpoint."""
    return {
        "message": "Hello from FastAPI",
        "database": settings.database_url,
        "port": settings.port
    }


@app.get("/config")
def get_config():
    """Get configuration (for debugging)."""
    if not settings.debug:
        raise HTTPException(status_code=403, detail="Not available in production")
    
    return {
        "database_url": settings.database_url,
        "port": settings.port,
        "debug": settings.debug,
        "cors_origins": settings.cors_origins
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.port)

