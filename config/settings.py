"""
Configuration settings for HireSight platform.
Handles database connection and application configuration.
Supports both environment variables (local) and Streamlit secrets (cloud).
"""

import os
from typing import Optional


class Settings:
    """Application settings and configuration."""
    
    # Try to import streamlit and check for secrets
    _has_secrets = False
    try:
        import streamlit as st
        # Check if secrets exist without raising an error
        try:
            if hasattr(st, 'secrets') and 'database' in st.secrets:
                _has_secrets = True
        except Exception:
            # Secrets don't exist or can't be accessed
            _has_secrets = False
    except ImportError:
        # Streamlit not installed
        pass
    
    # Database Configuration
    # Priority: Streamlit secrets > Environment variables > Defaults
    if _has_secrets:
        # Use Streamlit Cloud secrets (TOML format)
        import streamlit as st
        DB_HOST: str = st.secrets["database"]["host"]
        DB_PORT: int = int(st.secrets["database"]["port"])
        DB_NAME: str = st.secrets["database"]["name"]
        DB_USER: str = st.secrets["database"]["user"]
        DB_PASSWORD: str = st.secrets["database"]["password"]
    else:
        # Use environment variables (local development)
        DB_HOST: str = os.getenv("DB_HOST", "localhost")
        DB_PORT: int = int(os.getenv("DB_PORT", "5432"))
        DB_NAME: str = os.getenv("DB_NAME", "hiresight")
        DB_USER: str = os.getenv("DB_USER", "postgres")
        DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    
    # ML Model Configuration
    SPACY_MODEL: str = "en_core_web_sm"
    SENTENCE_TRANSFORMER_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384  # Dimension for all-MiniLM-L6-v2
    
    # Application Configuration
    MAX_RESUME_SIZE_MB: int = 5
    CACHE_TTL_MINUTES: int = 10
    BATCH_SIZE: int = 32
    
    # Property-Based Testing Configuration
    PBT_ITERATIONS: int = 100
    
    @classmethod
    def get_database_url(cls) -> str:
        """
        Construct database connection URL.
        
        Returns:
            PostgreSQL connection string
        """
        return (
            f"postgresql://{cls.DB_USER}:{cls.DB_PASSWORD}"
            f"@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}"
        )
    
    @classmethod
    def get_database_connection_params(cls) -> dict:
        """
        Get database connection parameters as dictionary.
        
        Returns:
            Dictionary with connection parameters
        """
        return {
            "host": cls.DB_HOST,
            "port": cls.DB_PORT,
            "database": cls.DB_NAME,
            "user": cls.DB_USER,
            "password": cls.DB_PASSWORD,
        }


# Global settings instance
settings = Settings()
