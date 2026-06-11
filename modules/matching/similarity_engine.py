import numpy as np
from langchain_community.embeddings import HuggingFaceEmbeddings
from utils.logger import logger

class ResumeJDSimilarityEngine:
    """
    Computes semantic similarity vectors between processed resumes and 
    job descriptions using local HuggingFace transformer representations.
    """
    def __init__(self) -> None:
        logger.info("Loading HuggingFace embedding model: all-MiniLM-L6-v2...")
        try:
            self.embeddings_model = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
            logger.info("HuggingFace embeddings framework initialized successfully.")
        except Exception as e:
            logger.critical(f"Failed to load sentence-transformer embeddings: {str(e)}")
            raise e

    def _calculate_cosine_similarity(self, vec_a: list[float], vec_b: list[float]) -> float:
        """Applies mathematical array structures to compute standard cosine similarity."""
        array_a = np.array(vec_a)
        array_b = np.array(vec_b)
        
        dot_product = np.dot(array_a, array_b)
        norm_a = np.linalg.norm(array_a)
        norm_b = np.linalg.norm(array_b)
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
            
        return float(dot_product / (norm_a * norm_b))

    def compute_match_percentage(self, resume_text: str, jd_text: str) -> float:
        """Transforms input text into spatial arrays to output a match score (0-100)."""
        if not resume_text.strip() or not jd_text.strip():
            logger.warning("Empty text strings passed to comparison matrix.")
            return 0.0
            
        try:
            # Vectorize text profiles asynchronously through sequential generation loops
            vectors = self.embeddings_model.embed_documents([resume_text, jd_text])
            
            similarity = self._calculate_cosine_similarity(vectors[0], vectors[1])
            match_percentage = round(similarity * 100, 2)
            
            logger.info(f"Vector matching calculation complete. Semantic Match: {match_percentage}%")
            return match_percentage
            
        except Exception as e:
            logger.error(f"Error processing vector array operations: {str(e)}")
            return 0.0