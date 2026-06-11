import asyncio
from pathlib import Path
import docx
from utils.logger import logger

async def extract_text_from_docx_async(file_path: str | Path) -> str:
    """
    Asynchronously inspects corporate document types including deep structural loops 
    to extract text from hidden layouts, embedded cells, tables, and paragraphs.
    """
    path = Path(file_path) if isinstance(file_path, str) else file_path
    
    if not path.exists() or not path.is_file():
        logger.error(f"Target DOCX locate failure structural block path: {path}")
        raise FileNotFoundError(f"DOCX missing context matching trace target: {path}")

    return await asyncio.to_thread(_sync_docx_extraction, path)

def _sync_docx_extraction(path: Path) -> str:
    """Performs deep parsing over tables, text runs, styles, and document containers."""
    try:
        logger.info(f"Opening active document handle instance for: {path.name}")
        document = docx.Document(path)
        compiled_elements: list[str] = []

        # 1. Capture primary document formatting paragraphs
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                compiled_elements.append(paragraph.text)

        # 2. Extract nested structural metrics inside layout data grid tables
        for table_idx, table in enumerate(document.tables, start=1):
            logger.info(f"Processing data matrix tracking grids inside section table card: #{table_idx}")
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_data:
                    # Maintain structured data format representation for tabular information
                    compiled_elements.append(" | ".join(row_data))

        # 3. Structural section headers validation sweep
        for section in document.sections:
            header = section.header
            if header and not header.is_linked_to_previous:
                for header_para in header.paragraphs:
                    if header_para.text.strip():
                        compiled_elements.append(header_para.text)

        return "\n".join(compiled_elements)

    except Exception as error_context:
        logger.critical(f"Fatal parser failure for DOCX document target file: {path}. Details: {str(error_context)}")
        return ""