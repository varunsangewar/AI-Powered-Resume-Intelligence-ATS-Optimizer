import asyncio
from pathlib import Path
import fitz  # PyMuPDF
from utils.logger import logger

async def extract_text_from_pdf_async(file_path: str | Path) -> str:
    """
    Asynchronously processes and extracts raw text lines from an uploaded PDF.
    Leverages Python 3.12 non-blocking executor hooks for safe threading interface.
    """
    path = Path(file_path) if isinstance(file_path, str) else file_path
    
    if not path.exists() or not path.is_file():
        logger.error(f"Target PDF locate failure structural block path: {path}")
        raise FileNotFoundError(f"PDF missing context matching trace target: {path}")

    # Offload the synchronous, CPU-bound parsing operation to an async executor loop
    return await asyncio.to_thread(_sync_pdf_extraction, path)

def _sync_pdf_extraction(path: Path) -> str:
    """Synchronous worker containing structural document context tracking loop blocks."""
    try:
        logger.info(f"Opening binary stream for PDF resource: {path.name}")
        extracted_content: list[str] = []
        
        with fitz.open(path) as document:
            logger.info(f"Ingesting structural maps for total pages: {len(document)}")
            
            for page_idx, page in enumerate(document, start=1):
                # Retrieve clean layout representations with block ordering flags
                page_text = page.get_text("text", flags=fitz.TEXTFLAGS_SEARCH)
                if page_text.strip():
                    extracted_content.append(f"\n--- [Page {page_idx}] ---\n{page_text}")
                    
        return "".join(extracted_content)
        
    except Exception as error_context:
        logger.critical(f"Fatal parsing breakdown on resource execution path: {path}. Error: {str(error_context)}")
        return ""