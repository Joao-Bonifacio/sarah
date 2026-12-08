# apps/ai-engine/app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Application settings."""
    
    # App config
    environment: str = "development"
    log_level: str = "INFO"
    
    # AI model config
    ollama_host: str = "http://localhost:11434"
    whisper_model: str = "base"
    whisper_device: str = "cpu"
    
    # API config
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

settings = Settings()
