"""
Configuration settings for the QA Test Case Generator application
"""
from pydantic_settings import BaseSettings
from typing import List, Optional
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "QA Test Case Generator"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = True
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Ollama Configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama2:13b"
    EMBEDDING_MODEL: str = "nomic-embed-text"
    OLLAMA_REQUEST_TIMEOUT: int = 1800  # 30 minutes (in seconds)
    
    # Backward compatibility - OLLAMA_TIMEOUT alias
    # Some agents reference OLLAMA_TIMEOUT instead of OLLAMA_REQUEST_TIMEOUT
    @property
    def OLLAMA_TIMEOUT(self):
        """Alias for OLLAMA_REQUEST_TIMEOUT for backward compatibility"""
        return self.OLLAMA_REQUEST_TIMEOUT
    
    # ChromaDB
    CHROMADB_PATH: str = "./data/chroma_db"
    
    # RAG Settings
    CHUNK_SIZE: int = 1500
    CHUNK_OVERLAP: int = 300
    TOP_K_RETRIEVAL: int = 7
    
    # Test Generation - Updated for 100-200 test cases per request
    MIN_TEST_CASES_PER_FEATURE: int = 5
    MAX_TEST_CASES_PER_FEATURE: int = 25  # Increased from 10

    # Test Case Priority Keywords
    HIGH_PRIORITY_KEYWORDS: List[str] = [
        "critical", "security", "authentication", "authorization",
        "payment", "transaction", "data loss", "corruption",
        "login", "admin", "core functionality", "main flow"
    ]
    
    MEDIUM_PRIORITY_KEYWORDS: List[str] = [
        "validation", "error handling", "notification",
        "report", "search", "filter", "export", "import"
    ]
    
    LOW_PRIORITY_KEYWORDS: List[str] = [
        "ui", "cosmetic", "formatting", "tooltip",
        "help text", "optional", "nice to have"
    ]
    
    # Test Case Type Keywords
    POSITIVE_TEST_KEYWORDS: List[str] = [
        "valid", "correct", "success", "happy path",
        "normal flow", "expected"
    ]
    
    NEGATIVE_TEST_KEYWORDS: List[str] = [
        "invalid", "incorrect", "error", "failure",
        "exception", "unauthorized", "forbidden"
    ]
    
    EDGE_CASE_KEYWORDS: List[str] = [
        "boundary", "limit", "edge", "extreme",
        "minimum", "maximum", "empty", "null"
    ]
    
    # File Upload
    UPLOAD_DIR: str = "./data/uploads"
    EXPORT_DIR: str = "./data/exports"
    MAX_UPLOAD_SIZE: int = 104857600  # 100MB (increased from 50MB)
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg"]
    
    # OCR (Optional - requires Tesseract)
    TESSERACT_CMD: Optional[str] = None
    
    # Figma Integration (Optional)
    FIGMA_ACCESS_TOKEN: Optional[str] = None
    
    # Logging
    LOG_FILE: str = "./logs/app.log"
    LOG_LEVEL: str = "INFO"
    LOG_ROTATION: str = "500 MB"
    
    # Redis Configuration (for queue system)
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    class Config:
        """Pydantic configuration"""
        env_file = ".env"
        case_sensitive = True
        extra = "allow"  # Allow extra fields from .env


# Global settings instance
settings = Settings()