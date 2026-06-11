import re
from typing import Final

# Compile optimized regular expression formulas as immutable runtime execution values
URL_REGEX: Final[re.Pattern[str]] = re.compile(r'https?://\S+|www\.\S+')
EMAIL_REGEX: Final[re.Pattern[str]] = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')
UNWANTED_CHARS_REGEX: Final[re.Pattern[str]] = re.compile(r'[•\t\*\|\-\_]')
MULTIPLE_SPACES_REGEX: Final[re.Pattern[str]] = re.compile(r'\s+')

def clean_resume_text(raw_text: str) -> str:
    """
    Transforms raw unformatted document strings into normalized data blocks.
    Removes tracking parameters while keeping semantic capitalization intact.
    """
    if not raw_text:
        return ""

    # Clean text using sequential regular expression mappings
    sanitized_text = URL_REGEX.sub(" ", raw_text)
    sanitized_text = EMAIL_REGEX.sub(" ", sanitized_text)
    sanitized_text = UNWANTED_CHARS_REGEX.sub(" ", sanitized_text)
    
    # Standardize varying quotation styles across platforms
    sanitized_text = sanitized_text.replace('“', '"').replace('”', '"').replace('’', "'")
    
    # Remove any non-ASCII characters to keep vector calculations balanced
    sanitized_text = sanitized_text.encode("ascii", errors="ignore").decode("ascii")
    
    # Compress scattered spaces down to clear sentence blocks
    sanitized_text = MULTIPLE_SPACES_REGEX.sub(" ", sanitized_text)
    
    return sanitized_text.strip()