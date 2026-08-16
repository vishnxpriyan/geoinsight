"""
Logging utilities for GeoInsight AI
"""

import logging
import os
from datetime import datetime

from utils.config import LOG_LEVEL, LOG_FILE

# Create logs directory if it doesn't exist
os.makedirs(os.path.dirname(LOG_FILE) if LOG_FILE else "./logs", exist_ok=True)


def get_logger(name):
    """
    Get or create a logger with the specified name.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        logging.Logger: Configured logger
    """
    logger = logging.getLogger(name)
    
    if logger.hasHandlers():
        return logger
    
    logger.setLevel(LOG_LEVEL)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(LOG_LEVEL)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler
    if LOG_FILE:
        try:
            file_handler = logging.FileHandler(LOG_FILE)
            file_handler.setLevel(LOG_LEVEL)
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)
        except Exception as e:
            logger.warning(f"Could not create file handler: {e}")
    
    return logger


def log_data_retrieval(source, count, error=None):
    """Log data retrieval operation."""
    logger = get_logger(__name__)
    if error:
        logger.error(f"Data retrieval from {source} failed: {error}")
    else:
        logger.info(f"Retrieved {count} records from {source}")


def log_analysis_step(step_name, duration_seconds):
    """Log analysis step completion."""
    logger = get_logger(__name__)
    logger.info(f"{step_name} completed in {duration_seconds:.2f}s")


def log_error(operation, error):
    """Log an error."""
    logger = get_logger(__name__)
    logger.error(f"{operation} failed: {error}")
