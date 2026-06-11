import os
from pathlib import Path
from groq import Groq
from utils.logger import logger

class ResumeChatEngine:
    """
    Handles context-aware document answering using raw text context window mapping 
    and direct streaming connections to the Groq Llama 3.3 model ecosystem.
    """
    def __init__(self):
        # Enforce structural .env loading directly from root pathing if variables leak
        if not os.getenv("GROQ_API_KEY"):
            try:
                from dotenv import load_dotenv
                root_path = Path(__file__).resolve().parent.parent.parent / '.env'
                load_dotenv(dotenv_path=root_path)
            except Exception:
                pass

        # Directly pull active credentials from the system context
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model_id = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        
        if self.api_key:
            self.client = Groq(api_key=self.api_key)
        else:
            self.client = None

    def answer_question(self, question: str, document_context: str) -> str:
        """
        Processes incoming user queries against the full parsed document string context block.
        Synchronous thread-safe call execution to prevent Streamlit rendering freezes.
        """
        if not document_context.strip():
            return "The active candidate profile is empty. Please upload a valid resume document."

        if not self.client:
            logger.error("Groq Client failed to initialize inside RAG Engine - missing API key.")
            return "RAG System Error: The platform API connection key is uninitialized."

        system_instruction = (
            "You are an expert technical interviewer and talent acquisition assistant. "
            "You are chatting with a recruiter about a candidate's resume profile.\n\n"
            "Use the provided candidate resume context below to answer the user's question accurately. "
            "If the answer cannot be confidently derived from the context, state that clearly. "
            "Keep your responses professional, analytical, and objective.\n\n"
            f"--- CANDIDATE RESUME CONTEXT ---\n{document_context}\n--------------------------------"
        )

        try:
            # Execute standard completion pass directly through a native endpoint
            response = self.client.chat.completions.create(
                model=self.model_id,
                messages=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": question}
                ],
                temperature=0.4
            )
            
            output = response.choices[0].message.content
            if output:
                return output.strip()
            return "The model returned an empty string response context."

        except Exception as rag_fault:
            logger.error(f"Groq RAG API communication failure: {str(rag_fault)}")
            return f"Retrieval communication failure encountered at model layer: {str(rag_fault)}"