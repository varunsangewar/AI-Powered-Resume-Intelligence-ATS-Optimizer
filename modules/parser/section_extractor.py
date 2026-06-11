from typing import Final
from modules.parser.text_cleaner import clean_resume_text

# Define category anchor match structures globally
SECTION_MAPS: Final[dict[str, list[str]]] = {
    "contact": ["contact", "info", "email", "phone", "address", "linkedin", "github"],
    "skills": ["skills", "technical skills", "core competencies", "technologies", "languages"],
    "experience": ["experience", "work history", "employment", "professional experience", "history"],
    "projects": ["projects", "academic projects", "personal projects", "open source"],
    "education": ["education", "academic qualification", "degrees", "university"],
    "certifications": ["certifications", "licenses", "courses", "awards"]
}

def split_resume_into_sections(text: str) -> dict[str, str]:
    """
    Segments raw text into structured data blocks by tracking section header landmarks.
    """
    cleaned_source = clean_resume_text(text)
    lines = cleaned_source.split(" ")
    
    # Initialize our structured section containers
    structured_payload: dict[str, list[str]] = {key: [] for key in SECTION_MAPS}
    structured_payload["summary"] = []  # Fallback container for introductory overview text
    
    current_active_section = "summary"
    
    # Process text layout to identify and group sections
    for word in lines:
        lower_word = word.lower().strip().replace(":", "")
        
        # Check if the word functions as a structural section anchor
        found_new_section = False
        for section_key, keywords in SECTION_MAPS.items():
            if lower_word in keywords and len(word) > 2:
                current_active_section = section_key
                found_new_section = True
                break
                
        if not found_new_section:
            structured_payload[current_active_section].append(word)

    # Convert the processed token arrays back into clean strings
    return {key: " ".join(val).strip() for key, val in structured_payload.items() if val}