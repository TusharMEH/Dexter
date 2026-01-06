"""
Retry Logic with Exponential Backoff
- Retries failed LLM calls
- Exponential delay between retries
"""

from functools import wraps
from typing import Callable, Any

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from dexter.config import get_settings
from dexter.utils.logging import get_logger


def with_retry(func: Callable) -> Callable:
    """
    Async retry decorator with exponential backoff.
    
    Usage:
        @with_retry
        async def call_llm():
            ...
    """
    settings = get_settings()
    logger = get_logger()
    
    @retry(
        stop=stop_after_attempt(settings.max_retries),
        wait=wait_exponential(multiplier=settings.retry_delay, min=1, max=10),
        retry=retry_if_exception_type(Exception),
        before_sleep=lambda retry_state: logger.warning(
            f"Retry attempt {retry_state.attempt_number} for {func.__name__}"
        ),
    )
    @wraps(func)
    async def wrapper(*args, **kwargs) -> Any:
        return await func(*args, **kwargs)
    
    return wrapper