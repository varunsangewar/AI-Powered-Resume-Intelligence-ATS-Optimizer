import os
from pathlib import Path
from typing import Tuple, Dict, Any
from groq import Groq
from utils.logger import logger

class ExecutionValidator:
    """
    Provides deterministic runtime verification sweeps to identify empty data structures, 
    corrupt file formats, and third-party API connectivity drops.
    """
    
    @staticmethod
    def validate_resume_text_content(text: str) -> Tuple[bool, str]:
        """Validates that extracted profile character streams conform to system baselines."""
        if not text or not isinstance(text, str):
            return False, "⚠️ Ingestion Refused: The extracted text stream is null or invalid."
        
        clean_text = text.strip()
        if len(clean_text) < 100:
            return False, "🚨 Profile Too Short: The uploaded document contains insufficient character count data to parse standard sections accurately."
            
        return True, "Success"

    @staticmethod
    def validate_job_description_payload(jd_text: str) -> Tuple[bool, str]:
        """Verifies that pasted job specifications contain sufficient tokens to build matrix comparisons."""
        if not jd_text or not isinstance(jd_text, str) or not jd_text.strip():
            return False, "⚠️ Match Aborted: The target Job Description text input block cannot be empty."
            
        if len(jd_text.strip()) < 50:
            return False, "⚠️ High Uncertainty: The provided job criteria is too vague to calculate valid semantic similarity scores."
            
        return True, "Success"

    @staticmethod
    def check_groq_api_infrastructure() -> Tuple[bool, str]:
        """
        Executes a localized probe to catch uninitialized credential environments
        or active internet connectivity dropouts before launching model calls.
        """
        api_key = os.getenv("GROQ_API_KEY")
        model_id = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

        if not api_key:
            return False, "🔑 Configuration Failure: The GROQ_API_KEY environment property is entirely uninitialized inside your .env file."

        try:
            # Drop a shallow, low-token verification payload to test global handshake routing lines
            client = Groq(api_key=api_key, timeout=4.0)
            client.chat.completions.create(
                model=model_id,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=2
            )
            return True, "Operational"
        except Exception as network_fault:
            logger.error(f"External API Handshake dropped at gateway: {str(network_fault)}")
            return False, "🌐 Transmission Interrupted: Unable to connect to Groq cloud servers. Verify your internet connection or API request quotas."