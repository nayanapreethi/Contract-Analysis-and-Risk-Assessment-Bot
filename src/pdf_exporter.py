"""
PDF Export Module
Generates professional PDF reports for contract analysis
"""
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from pathlib import Path

from config import EXPORTS_DIR

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

try:
    from fpdf2 import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False


@dataclass
class ReportSection:
    """Represents a section in the report"""
    title: str
    content: str
    content_type: str = "text"  # text, table, list
    level: int = 1  # 1 = h1, 2 = h2, 3 = h3


class PDFExporter:
    """Main PDF export class"""
    
    def __init__(self, output_dir: Path = EXPORTS_DIR):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_risk_report(self,
                           contract_name: str,
                           risk_assessment: Dict,
                           summary: str = "",
                           clauses: List[Dict] = None,
                           recommendations: List[str] = None) -> str:
        """
        Generate a comprehensive risk assessment report
        
        Args:
            contract_name: Name of the contract
            risk_assessment: Risk assessment data
            summary: Executive summary
            clauses: List of clause analysis
            recommendations: List of recommendations
        
        Returns:
            Path to generated PDF
        """
        if REPORTLAB_AVAILABLE:
            return self._generate_with_reportlab(
                contract_name, risk_assessment, summary, clauses, recommendations
            )
        elif FPDF_AVAILABLE:
            return self._generate_with_fpdf(
                contract_name, risk_assessment, summary, clauses, recommendations
            )
        else:
            raise RuntimeError("No PDF library available. Install reportlab or fpdf2.")
    
    def _generate_with_reportlab(self,
                                contract_name: str,
                                risk_assessment: Dict,
                                summary: str,
                                clauses: List[Dict],
                                recommendations: List[str]) -> str:
        """Generate PDF using reportlab"""
        styles = getSampleStyleSheet()
        
        # Create custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1a365d")
        )
        
        heading1_style = ParagraphStyle(
            'Heading1',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.HexColor("#2d3748")
        )
        
        heading2_style = ParagraphStyle(
            'Heading2',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            textColor=colors.HexColor("#4a5568")
        )
        
        normal_style = ParagraphStyle(
            'Normal',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            leading=14
        )
        
        # Build document
        filename = f"Risk_Report_{contract_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = self.output_dir / filename
        
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        story = []
        
        # Title
        story.append(Paragraph(
            f"Contract Risk Assessment Report<br/>{contract_name}",
            title_style
        ))
        story.append(Spacer(1, 20))
        
        # Date
        story.append(Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y at %H:%M')}",
            ParagraphStyle('Date', parent=normal_style, alignment=TA_CENTER)
        ))
        story.append(Spacer(1, 30))
        
        # Executive Summary
        if summary:
            story.append(Paragraph("Executive Summary", heading1_style))
            story.append(Paragraph(summary, normal_style))
            story.append(Spacer(1, 20))
        
        # Risk Overview
        if risk_assessment:
            story.append(Paragraph("Risk Overview", heading1_style))
            
            overall = risk_assessment.get('overall_risk', {})
            score = overall.get('score', 0)
            level = overall.get('level', 'Unknown')
            
            # Risk score visualization
            risk_data = [
                ['Overall Risk Score', f"{score}%"],
                ['Risk Level', level.upper()],
                ['Total Issues Found', str(risk_assessment.get('total_risks', 0))]
            ]
            
            risk_table = Table(risk_data, colWidths=[2.5*inch, 2*inch])
            risk_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f7fafc')),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2d3748')),
                ('BACKGROUND', (1, 0), (1, -1), colors.HexColor('#e2e8f0')),
                ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#1a202c')),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            story.append(risk_table)
            story.append(Spacer(1, 20))
            
            # Risk Summary by Level
            if risk_assessment.get('risk_summary'):
                story.append(Paragraph("Issues by Risk Level", heading2_style))
                
                summary_data = risk_assessment['risk_summary']
                level_data = [
                    ['Critical', str(summary_data.get('critical', 0))],
                    ['High', str(summary_data.get('high', 0))],
                    ['Medium', str(summary_data.get('medium', 0))],
                    ['Low', str(summary_data.get('low', 0))]
                ]
                
                level_table = Table(level_data, colWidths=[2*inch, 1*inch])
                level_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f7fafc')),
                    ('BACKGROUND', (1, 0), (1, 0), colors.HexColor('#fc8181')),  # Critical - red
                    ('BACKGROUND', (1, 1), (1, 1), colors.HexColor('#f6ad55')),  # High - orange
                    ('BACKGROUND', (1, 2), (1, 2), colors.HexColor('#faf089')),  # Medium - yellow
                    ('BACKGROUND', (1, 3), (1, 3), colors.HexColor('#68d391')),  # Low - green
                    ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('ALIGN', (1, 0), (1, -1), 'CENTER'),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                ]))
                story.append(level_table)
                story.append(Spacer(1, 20))
        
        # Detailed Risk Analysis
        if risk_assessment.get('risks'):
            story.append(Paragraph("Detailed Risk Analysis", heading1_style))
            
            for idx, risk in enumerate(risk_assessment['risks'][:15]):  # Limit to 15 risks
                story.append(Paragraph(
                    f"{idx + 1}. {risk.get('title', 'Unknown Risk')}",
                    heading2_style
                ))
                
                risk_content = f"""
                    <b>Risk Level:</b> {risk.get('level', 'Unknown').upper()}<br/>
                    <b>Category:</b> {risk.get('category', 'General')}<br/>
                    <b>Description:</b> {risk.get('description', 'No description')}<br/>
                    <b>Recommendation:</b> {risk.get('recommendation', 'No recommendation')}
                """
                story.append(Paragraph(risk_content, normal_style))
                
                if risk.get('alternative_clause'):
                    story.append(Spacer(1, 5))
                    story.append(Paragraph(
                        "<b>Suggested Alternative:</b>",
                        ParagraphStyle('Alt', parent=normal_style, textColor=colors.HexColor('#2b6cb0'))
                    ))
                    story.append(Paragraph(risk.get('alternative_clause'), normal_style))
                
                story.append(Spacer(1, 15))
        
        # Missing Clauses
        if risk_assessment.get('missing_clauses'):
            story.append(Paragraph("Missing Important Clauses", heading1_style))
            for clause in risk_assessment['missing_clauses']:
                story.append(Paragraph(f"• {clause}", normal_style))
            story.append(Spacer(1, 15))
        
        # Recommendations
        if recommendations:
            story.append(Paragraph("Recommendations", heading1_style))
            for idx, rec in enumerate(recommendations):
                story.append(Paragraph(f"{idx + 1}. {rec}", normal_style))
            story.append(Spacer(1, 15))
        
        # Footer disclaimer
        story.append(Spacer(1, 30))
        story.append(Paragraph(
            """
            <b>Disclaimer:</b> This report is generated by an AI-powered contract analysis tool 
            and does not constitute legal advice. Please consult with a qualified legal 
            professional before making any decisions based on this analysis.
            """,
            ParagraphStyle('Disclaimer', parent=normal_style, fontSize=8, textColor=colors.gray)
        ))
        
        # Build PDF
        doc.build(story)
        
        return str(filepath)
    
    def _generate_with_fpdf(self,
                           contract_name: str,
                           risk_assessment: Dict,
                           summary: str,
                           clauses: List[Dict],
                           recommendations: List[str]) -> str:
        """Generate PDF using fpdf2 (simpler alternative)"""
        pdf = FPDF()
        pdf.add_page()
        
        # Title
        pdf.set_font("Arial", "B", 24)
        pdf.set_text_color(26, 54, 93)
        pdf.cell(0, 15, f"Contract Risk Assessment Report", ln=True, align="C")
        pdf.ln(5)
        pdf.set_font("Arial", "", 12)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 10, f"Contract: {contract_name}", ln=True, align="C")
        pdf.cell(0, 10, f"Generated: {datetime.now().strftime('%d %B %Y at %H:%M')}", ln=True, align="C")
        pdf.ln(10)
        
        # Executive Summary
        if summary:
            pdf.set_font("Arial", "B", 14)
            pdf.set_text_color(45, 55, 72)
            pdf.cell(0, 10, "Executive Summary", ln=True)
            pdf.ln(3)
            pdf.set_font("Arial", "", 10)
            pdf.set_text_color(0, 0, 0)
            pdf.multi_cell(0, 6, summary)
            pdf.ln(10)
        
        # Risk Overview
        if risk_assessment:
            pdf.set_font("Arial", "B", 14)
            pdf.set_text_color(45, 55, 72)
            pdf.cell(0, 10, "Risk Overview", ln=True)
            pdf.ln(3)
            
            overall = risk_assessment.get('overall_risk', {})
            pdf.set_font("Arial", "", 10)
            pdf.cell(0, 8, f"Risk Score: {overall.get('score', 0)}%", ln=True)
            pdf.cell(0, 8, f"Risk Level: {overall.get('level', 'Unknown').upper()}", ln=True)
            pdf.cell(0, 8, f"Total Issues: {risk_assessment.get('total_risks', 0)}", ln=True)
            pdf.ln(10)
        
        # Build filename
        filename = f"Risk_Report_{contract_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = self.output_dir / filename
        pdf.output(str(filepath))
        
        return str(filepath)
    
    def generate_clause_report(self,
                             contract_name: str,
                             clauses: List[Dict],
                             contract_type: str = "Unknown") -> str:
        """Generate a clause-by-clause analysis report"""
        
        if not REPORTLAB_AVAILABLE:
            raise RuntimeError("reportlab library required for clause reports")
        
        styles = getSampleStyleSheet()
        filename = f"Clause_Analysis_{contract_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = self.output_dir / filename
        
        doc = SimpleDocTemplate(str(filepath), pagesize=letter)
        story = []
        
        # Title
        story.append(Paragraph(
            f"Clause-by-Clause Analysis<br/>{contract_name}",
            ParagraphStyle('Title', parent=styles['Heading1'], fontSize=24, 
                         alignment=TA_CENTER, textColor=colors.HexColor("#1a365d"))
        ))
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"Contract Type: {contract_type}", 
                              ParagraphStyle('Subtitle', alignment=TA_CENTER)))
        story.append(Spacer(1, 20))
        
        # Clauses
        for idx, clause in enumerate(clauses):
            story.append(Paragraph(
                f"{idx + 1}. {clause.get('title', 'Clause')}",
                styles['Heading2']
            ))
            story.append(Paragraph(
                f"<b>Type:</b> {clause.get('type', 'General')}",
                styles['Normal']
            ))
            
            text = clause.get('text', '')
            if len(text) > 500:
                text = text[:500] + "..."
            
            story.append(Paragraph(
                f"<b>Content:</b> {text}",
                styles['Normal']
            ))
            
            if clause.get('risk_indicators'):
                story.append(Paragraph(
                    f"<b>Risk Indicators:</b> {', '.join(clause.get('risk_indicators', []))}",
                    ParagraphStyle('Risk', parent=styles['Normal'], 
                                 textColor=colors.HexColor("#c53030"))
                ))
            
            story.append(Spacer(1, 15))
        
        doc.build(story)
        return str(filepath)
    
    def generate_compliance_report(self,
                                  contract_name: str,
                                  compliance_issues: List[Dict],
                                  missing_clauses: List[str]) -> str:
        """Generate a compliance check report"""
        
        if not REPORTLAB_AVAILABLE:
            raise RuntimeError("reportlab library required for compliance reports")
        
        filename = f"Compliance_Report_{contract_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = self.output_dir / filename
        
        doc = SimpleDocTemplate(str(filepath), pagesize=letter)
        story = []
        
        story.append(Paragraph(
            f"Legal Compliance Report<br/>{contract_name}",
            ParagraphStyle('Title', parent=styles['Heading1'], fontSize=24,
                         alignment=TA_CENTER, textColor=colors.HexColor("#1a365d"))
        ))
        story.append(Spacer(1, 20))
        
        # Compliance Issues
        story.append(Paragraph("Compliance Considerations", styles['Heading1']))
        for issue in compliance_issues:
            story.append(Paragraph(
                f"• <b>{issue.get('rule', 'General')}:</b> {issue.get('description', '')}",
                styles['Normal']
            ))
            story.append(Paragraph(
                f"  Recommendation: {issue.get('recommendation', '')}",
                styles['Normal']
            ))
            story.append(Spacer(1, 8))
        
        # Missing Clauses
        if missing_clauses:
            story.append(Spacer(1, 15))
            story.append(Paragraph("Missing Standard Clauses", styles['Heading1']))
            for clause in missing_clauses:
                story.append(Paragraph(f"• {clause}", styles['Normal']))
        
        doc.build(story)
        return str(filepath)
    
    def get_export_directory(self) -> Path:
        """Get the export directory path"""
        return self.output_dir
    
    def list_exports(self) -> List[Dict[str, str]]:
        """List all exported files"""
        exports = []
        if self.output_dir.exists():
            for f in self.output_dir.glob("*.pdf"):
                stat = f.stat()
                exports.append({
                    "filename": f.name,
                    "path": str(f),
                    "size": f"{stat.st_size / 1024:.1f} KB",
                    "created": datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d %H:%M")
                })
        return exports
    
    def delete_export(self, filename: str) -> bool:
        """Delete an exported file"""
        filepath = self.output_dir / filename
        if filepath.exists():
            filepath.unlink()
            return True
        return False


class ExportManager:
    """Manages all export operations"""
    
    def __init__(self):
        self.pdf_exporter = PDFExporter()
    
    def generate_full_report(self,
                           contract_name: str,
                           risk_assessment: Dict,
                           summary: str,
                           clauses: List[Dict],
                           recommendations: List[str],
                           compliance_issues: List[Dict],
                           missing_clauses: List[str]) -> Dict[str, str]:
        """
        Generate complete analysis report with all components
        
        Returns:
            Dictionary with paths to generated files
        """
        results = {}
        
        # Main risk report
        risk_path = self.pdf_exporter.generate_risk_report(
            contract_name, risk_assessment, summary, clauses, recommendations
        )
        results["risk_report"] = risk_path
        
        # Clause analysis
        clause_path = self.pdf_exporter.generate_clause_report(
            contract_name, clauses
        )
        results["clause_report"] = clause_path
        
        # Compliance report
        if compliance_issues or missing_clauses:
            compliance_path = self.pdf_exporter.generate_compliance_report(
                contract_name, compliance_issues, missing_clauses
            )
            results["compliance_report"] = compliance_path
        
        return results


def create_pdf_exporter() -> PDFExporter:
    """Factory function to create PDF exporter"""
    return PDFExporter()


def create_export_manager() -> ExportManager:
    """Factory function to create export manager"""
    return ExportManager()
