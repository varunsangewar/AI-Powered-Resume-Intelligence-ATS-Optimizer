import os
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from utils.logger import logger

class PDFReportGenerator:
    """
    Leverages ReportLab layout blocks to compile a polished, professional 
    PDF evaluation report document for the candidate.
    """
    def __init__(self):
        self.output_dir = Path("uploads/reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def build_resume_report(self, filename: str, data_payload: dict) -> str:
        """Generates a layout-perfect PDF audit sheet and returns the file path path string."""
        target_path = self.output_dir / f"Report_{Path(filename).stem}.pdf"
        
        try:
            # Initialize core document frame layout constraints
            doc = SimpleDocTemplate(
                str(target_path),
                pagesize=letter,
                rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54
            )
            
            story = []
            styles = getSampleStyleSheet()
            
            # Custom Aesthetic Palette Brand Colors
            primary_color = colors.HexColor("#1A365D")   # Deep Corporate Navy
            secondary_color = colors.HexColor("#2B6CB0") # Indigo Accent
            text_dark = colors.HexColor("#2D3748")       # Charcoal Body Text
            
            # Custom Typography Style Registrations
            title_style = ParagraphStyle(
                'DocTitle', parent=styles['Heading1'], fontSize=24, 
                leading=28, textColor=primary_color, spaceAfter=15
            )
            h2_style = ParagraphStyle(
                'SectionHeader', parent=styles['Heading2'], fontSize=16, 
                leading=20, textColor=secondary_color, spaceBefore=12, spaceAfter=8
            )
            body_style = ParagraphStyle(
                'BodyDark', parent=styles['BodyText'], fontSize=10, 
                leading=14, textColor=text_dark
            )
            
            # 1. Document Branding Header Block
            story.append(Paragraph("🧬 Resume Intelligence Audit Report", title_style))
            story.append(Paragraph(f"Target Evaluation Profile Source: <b>{filename}</b>", body_style))
            story.append(Spacer(1, 15))
            
            # 2. Executive Metrics Scorecard Summary Table Grid
            story.append(Paragraph("📊 Executive Scorecard Matrix", h2_style))
            grid_data = [
                [Paragraph("<b>Evaluation Metric Pillar</b>", body_style), Paragraph("<b>Performance Score Index</b>", body_style)],
                [Paragraph("Simulated ATS Compliance Rating", body_style), Paragraph(f"<b>{data_payload.get('ats_score', 85)} / 100</b>", body_style)],
                [Paragraph("Semantic Job Alignment Score", body_style), Paragraph(f"<b>{data_payload.get('jd_score', 75)} %</b>", body_style)],
            ]
            
            metric_table = Table(grid_data, colWidths=[250, 150])
            metric_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (1, 0), colors.HexColor("#EDF2F7")),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('ALIGN', (1, 0), (1, -1), 'CENTER'),
                ('LINEBELOW', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ]))
            story.append(metric_table)
            story.append(Spacer(1, 15))
            
            # 3. Missing Technical Competencies Vector Gaps
            story.append(Paragraph("🔴 Identified Structural Skill Gaps", h2_style))
            gaps = data_payload.get("missing_skills", [])
            gap_text = ", ".join(gaps) if gaps else "No critical operational technical gaps detected inside text segments."
            story.append(Paragraph(gap_text, body_style))
            story.append(Spacer(1, 15))
            
            # 4. Strategic AI Development Roadmap Advice
            story.append(Paragraph("💡 AI Strategic Development Advice", h2_style))
            advice = data_payload.get("advice", "Continue optimizing portfolio project descriptions using strong, quantified engineering action verbs.")
            story.append(Paragraph(advice, body_style))
            
            # Build Document Content Flows Safely
            doc.build(story)
            return str(target_path)
            
        except Exception as pdf_fault:
            logger.error(f"ReportLab compilation failure: {str(pdf_fault)}")
            raise pdf_fault