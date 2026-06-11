from pathlib import Path
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.logger import logger

# Python 3.12 Absolute Directory Path Resolution
CHROMA_DIR = Path(__file__).resolve().parent.parent.parent / "chroma_db"

class ResumeVectorStoreManager:
    """
    Manages local document persistence layers using ChromaDB vector collections 
    and HuggingFace embedding structures.
    """
    def __init__(self) -> None:
        """Initializes vector indexing pipeline frameworks with structural instance context."""
        logger.info("Initializing vector indexing pipeline frameworks...")
        try:
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
            self.chroma_path = str(CHROMA_DIR)
        except Exception as e:
            logger.error(f"Failed to initialize embedding links for storage layer: {str(e)}")
            raise e

    def index_resume_text(self, resume_id: str, clean_text: str) -> bool:
        """
        Chunks and vectorizes raw document text using a recursive character splitter,
        appending tracking indices directly to the local Chroma storage path.
        """
        if not clean_text.strip():
            logger.warning(f"Aborting vector storage write. Resume text context empty for ID: {resume_id}")
            return False
            
        try:
            logger.info(f"Generating document chunk indices for tracking index ID: {resume_id}")
            
            # Smart Chunking: Creates overlapping windows to prevent semantic loss at boundaries
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                length_function=len
            )
            text_chunks = text_splitter.split_text(clean_text)
            
            if not text_chunks:
                text_chunks = [clean_text]  # Fallback array
                
            # Create trace validation metadata records
            metadata_records = [{"resume_id": resume_id, "chunk_index": idx} for idx in range(len(text_chunks))]
            
            # Persistent write operations onto local db disks
            Chroma.from_texts(
                texts=text_chunks,
                embedding=self.embeddings,
                metadatas=metadata_records,
                persist_directory=self.chroma_path
            )
            logger.info(f"Successfully committed {len(text_chunks)} vector blocks onto Chroma DB collections.")
            return True
            
        except Exception as e:
            logger.critical(f"Chroma transactional write mapping error trace: {str(e)}")
            return False