import os
import asyncio
from groq import Groq
from dotenv import load_dotenv
from utils.logger import logger

# Automatically pull values from root level environment files
load_dotenv()

class GroqAIClient:
    """
    Handles secure communication loops with the Groq API system 
    to process lightning-fast LLM model inferences.
    """
    def __init__(self) -> None:
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key or "your_actual_groq" in self.api_key:
            logger.critical("Valid GROQ_API_KEY value is missing inside .env configuration structure.")
            raise ValueError("Missing GROQ_API_KEY configuration value.")
            
        self.client = Groq(api_key=self.api_key)
        
        # Read model dynamically from .env with a robust, non-decommissioned production fallback
        self.default_model = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")
        logger.info(f"Groq client targeting active production model: {self.default_model}")

    async def generate_inference_async(self, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
        """
        Executes an asynchronous inference call against Groq endpoints 
        to maximize non-blocking thread execution performance.
        """
        return await asyncio.to_thread(self._sync_inference_worker, system_prompt, user_prompt, temperature)

    def _sync_inference_worker(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        """Executes the synchronous request workflow across network boundaries."""
        try:
            logger.info(f"Dispatching inference payload sequence to Groq via model: {self.default_model}")
            completion = self.client.chat.completions.create(
                model=self.default_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                max_tokens=2048
            )
            
            response_content = completion.choices[0].message.content
            if not response_content:
                return "Error: AI engine returned an empty response string."
                
            return response_content.strip()
            
        except Exception as e:
            logger.error(f"Inference delivery transaction breakdown: {str(e)}")
            return f"Error executing inference layer operations: {str(e)}"