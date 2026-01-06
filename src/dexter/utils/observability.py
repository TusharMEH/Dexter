"""
LangSmith Observability Setup
- Traces all LLM calls
- Token usage tracking
"""

import os
from dexter.config import get_settings
from dexter.utils.logging import get_logger


def setup_langsmith() -> None:
    """
    Initialize LangSmith tracing.
    Sets env vars that LangChain reads automatically.
    """
    settings = get_settings()
    logger = get_logger()
    
    os.environ["LANGCHAIN_TRACING_V2"] = str(settings.langchain_tracing_v2).lower()
    os.environ["LANGCHAIN_API_KEY"] = settings.langchain_api_key.get_secret_value()
    os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project
    os.environ["LANGCHAIN_ENDPOINT"] = settings.langchain_endpoint
    
    logger.info(f"LangSmith initialized | Project: {settings.langchain_project}")