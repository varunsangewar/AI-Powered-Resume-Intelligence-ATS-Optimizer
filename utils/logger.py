import logging
import sys
from typing import Final

# Python 3.12 Final Variable Type Hinting
LOG_FORMAT: Final[str] = (
    "[%(asctime)s] %(levelname)s [%(name)s:%(filename)s:%(lineno)d] -> %(message)s"
)

def setup_custom_logger(module_name: str = "ResumeIntelligence") -> logging.Logger:
    """Initializes a structured standard out logging channel."""
    logger = logging.getLogger(module_name)
    
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(logging.Formatter(LOG_FORMAT))
        logger.addHandler(console_handler)
        logger.propagate = False
        
    return logger

logger = setup_custom_logger()