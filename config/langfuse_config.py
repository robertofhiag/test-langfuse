"""
LangFuse configuration module for observability and tracing.
"""
import os
from typing import Optional
from langfuse import Langfuse
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class LangFuseConfig:
    """Configuration class for LangFuse integration."""
    
    def __init__(self):
        self.public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
        self.secret_key = os.getenv("LANGFUSE_SECRET_KEY")
        self.host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
        
        if not self.public_key or not self.secret_key:
            raise ValueError(
                "LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY must be set in environment variables"
            )
    
    def get_langfuse_client(self) -> Langfuse:
        """Initialize and return LangFuse client."""
        return Langfuse(
            public_key=self.public_key,
            secret_key=self.secret_key,
            host=self.host
        )

# Global instance
langfuse_config = LangFuseConfig()
