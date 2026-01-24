"""
CompetiScout Configuration Module
Centralizes all environment variables and system settings
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

class Config:
    """Configuration management for CompetiScout"""
    
    # API Keys
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
    
    # Model Settings
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.3"))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "8000"))
    
    # Embedding Settings
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    VECTOR_DIMENSION = int(os.getenv("VECTOR_DIMENSION", "384"))
    
    # Search Settings
    TAVILY_MAX_RESULTS = 10
    TAVILY_SEARCH_DEPTH = "advanced"
    
    # Scraping Settings
    REQUEST_TIMEOUT = 10
    MAX_CONTENT_LENGTH = 50000  # Maximum characters per scraped page
    
    # Project Paths
    PROJECT_ROOT = Path(__file__).parent
    FAISS_INDEX_DIR = PROJECT_ROOT / "faiss_index"
    REPORTS_DIR = PROJECT_ROOT / "reports"
    
    # Agent Settings
    MAX_ITERATIONS = 5  # Maximum LangGraph iterations
    
    @classmethod
    def validate(cls):
        """Validate that all required API keys are set"""
        if not cls.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        if not cls.TAVILY_API_KEY:
            raise ValueError("TAVILY_API_KEY not found in environment variables")
        return True
    
    @classmethod
    def setup_directories(cls):
        """Create necessary directories if they don't exist"""
        cls.FAISS_INDEX_DIR.mkdir(exist_ok=True)
        cls.REPORTS_DIR.mkdir(exist_ok=True)

# Validate configuration on import
try:
    Config.validate()
    Config.setup_directories()
except ValueError as e:
    print(f"Configuration Warning: {e}")
    print("Please set up your .env file with the required API keys.")
