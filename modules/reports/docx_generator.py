import os
import json
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from utils.logger import logger

class MultiFormatExporter:
    """
    Handles file export routines to write structured audit metrics 
    natively into .docx word processing and structured .json schemas.
    """
    def __init__(self):
        self.output_dir = Path("uploads/reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_docx_report(self, filename: str, data_payload: dict) -> str:
        """Assembles a clean, professionally formatted Microsoft Word document asset."""
        target_path = self.output_dir / f"Report_{Path(filename).stem}.docx"
        
        try:
            doc = Document()
            
            # Establish standard 1-inch margins
            for section in doc.sections:
                section.top_margin = Inches(1)
                section.bottom_margin = Inches(1)
                section.left_margin = Inches(1)
                section.right_margin = Inches(1)

            # --- Typography Configuration ---
            style_normal = doc.styles['Normal']
            font = style_normal.font
            font.name = 'Calibri'
            font.size = Pt(11)

            # --- Document Header Title ---
            title_p = doc.add_paragraph()
            title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            title_run = title_p.add_run("🧬 RESUME INTELLIGENCE AUDIT REPORT")
            title_run.font.size = Pt(20)
            title_run.bold = True
            
            meta_p = doc.add_paragraph()
            meta_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            meta_p.add_run(f"Target Source Profile: {filename}\n").italic = True
            
            doc.add_paragraph("—" * 50).alignment = WD_ALIGN_PARAGRAPH.CENTER

            # --- Scorecard Section ---
            h1 = doc.add_paragraph()
            h1.add_run("📊 Executive Scorecard Matrix").bold = True
            h1.runs[0].font.size = Pt(14)
            
            table = doc.add_table(rows=3, cols=2)
            table.style = 'Light Shading Accent 1'
            
            # Header Row
            table.cell(0, 0).text = "Evaluation Metric Pillar"
            table.cell(0, 1).text = "Performance Index Rating"
            table.cell(0, 0).paragraphs[0].runs[0].font.bold = True
            table.cell(0, 1).paragraphs[0].runs[0].font.bold = True
            
            # Data Rows
            table.cell(1, 0).text = "Simulated ATS Compliance Rating"
            table.cell(1, 1).text = f"{data_payload.get('ats_score', 85)} / 100"
            table.cell(2, 0).text = "Semantic Job Alignment Score"
            table.cell(2, 1).text = f"{data_payload.get('jd_score', 75)}%"

            doc.add_paragraph() # Spacer

            # --- Competency Gaps Section ---
            h2 = doc.add_paragraph()
            h2.add_run("🔴 Identified Structural Skill Gaps").bold = True
            h2.runs[0].font.size = Pt(14)
            
            gaps = data_payload.get("missing_skills", [])
            gap_text = ", ".join(gaps) if gaps else "No critical operational technical gaps detected."
            doc.add_paragraph(gap_text)

            doc.add_paragraph() # Spacer

            # --- AI Advice Section ---
            h3 = doc.add_paragraph()
            h3.add_run("💡 AI Strategic Development Advice").bold = True
            h3.runs[0].font.size = Pt(14)
            
            advice_text = data_payload.get("advice", "Continue optimizing your description context fields.")
            doc.add_paragraph(advice_text)

            doc.save(str(target_path))
            return str(target_path)

        except Exception as docx_fault:
            logger.error(f"Microsoft Word document generator compilation failure: {str(docx_fault)}")
            raise docx_fault

    def generate_json_schema(self, filename: str, data_payload: dict) -> str:
        """Compiles analysis vectors into structured JSON files for external integrations."""
        target_path = self.output_dir / f"Data_{Path(filename).stem}.json"
        
        try:
            export_map = {
                "source_profile": filename,
                "telemetry_metrics": {
                    "ats_score_rating": data_payload.get("ats_score", 85),
                    "semantic_jd_match_ratio": data_payload.get("jd_score", 75)
                },
                "isolated_skill_gaps": data_payload.get("missing_skills", []),
                "optimization_advisory_text": data_payload.get("advice", "")
            }
            
            with open(target_path, "w", encoding="utf-8") as json_file:
                json.dump(export_map, json_file, indent=4, ensure_ascii=False)
                
            return str(target_path)

        except Exception as json_fault:
            logger.error(f"JSON raw array export pipeline anomaly: {str(json_fault)}")
            raise json_fault