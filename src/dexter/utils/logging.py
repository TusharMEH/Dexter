"""
Simple Logging Configuration
- Timestamp + Level + Message
- Console + File output
"""

import logging
from pathlib import Path
from datetime import datetime

from dexter.config import get_settings


def setup_logging() -> logging.Logger:
    """Setup simple logging"""
    settings = get_settings()
    
    # Ensure log directory exists
    log_path = Path(settings.log_file_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger("dexter")
    logger.setLevel(getattr(logging, settings.log_level))
    
    # Format: 2024-12-03 14:30:00 | INFO | Message here
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Console handler
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)
    
    # File handler
    file_handler = logging.FileHandler(settings.log_file_path)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger


def get_logger() -> logging.Logger:
    """Get the dexter logger"""
    return logging.getLogger("dexter")