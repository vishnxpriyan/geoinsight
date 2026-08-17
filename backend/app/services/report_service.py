"""
Report Generation Service
Generates downloadable PDF Executive Reports using ReportLab, alongside CSV and GeoJSON spatial exports.
"""

from typing import Dict, Any, Optional
import io
import time
import pandas as pd
import geopandas as gpd

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from app.utils.logging import get_logger

logger = get_logger(__name__)

def generate_pdf_report(
    session_state: Dict[str, Any]
) -> bytes:
    """
    Generate a formal PDF analysis report with project summary, KPIs, service shadow counts, and statutory disclaimers.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Palette
    c_primary = colors.HexColor("#0B1B3D")
    c_accent = colors.HexColor("#0284C7")
    c_text = colors.HexColor("#1E293B")
    c_danger = colors.HexColor("#DC2626")
    c_light = colors.HexColor("#F8FAFC")
    
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=26,
        textColor=c_primary
    )
    
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=11,
        leading=14,
        textColor=c_accent
    )
    
    h2_style = ParagraphStyle(
        "SectionH2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=c_primary,
        spaceBefore=12,
        spaceAfter=6
    )
    
    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=c_text
    )
    
    disclaimer_style = ParagraphStyle(
        "DisclaimerBody",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#64748B")
    )
    
    elements = []
    
    # Header Banner
    elements.append(Paragraph("GeoInsight AI", title_style))
    elements.append(Paragraph("AI-Powered Public Service Accessibility & Infrastructure Planning Report", subtitle_style))
    elements.append(Spacer(1, 8))
    elements.append(HRFlowable(width="100%", thickness=2, color=c_accent, spaceAfter=14))
    
    # Metadata Box Table
    study_label = session_state.get("study_area_label", "Trichy, Tamil Nadu, India")
    grid = session_state.get("grid")
    grid_count = len(grid) if grid is not None else 0
    date_str = time.strftime("%Y-%m-%d %H:%M:%S")
    
    meta_data = [
        [Paragraph("<b>Study Area:</b>", body_style), Paragraph(str(study_label), body_style),
         Paragraph("<b>Date Generated:</b>", body_style), Paragraph(date_str, body_style)],
        [Paragraph("<b>Total Grid Cells:</b>", body_style), Paragraph(f"{grid_count:,}", body_style),
         Paragraph("<b>Primary Engine:</b>", body_style), Paragraph("GIS + OSMnx + Scikit-Learn", body_style)]
    ]
    
    meta_table = Table(meta_data, colWidths=[1.3*inch, 2.3*inch, 1.3*inch, 2.3*inch])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_light),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
    ]))
    elements.append(meta_table)
    elements.append(Spacer(1, 14))
    
    # Section 1: Facilities Retrieved
    elements.append(Paragraph("1. OpenStreetMap Baseline Facilities", h2_style))
    osm_counts = session_state.get("osm_counts", {})
    fac_data = [["Service Layer", "Records Retrieved from OSM", "Data Source Status"]]
    for svc, count in osm_counts.items():
        fac_data.append([svc, str(count), "Authentic OpenStreetMap Live Data"])
    if len(fac_data) == 1:
        fac_data.append(["All Services", "Awaiting Location Fetch", "Data Unavailable"])
        
    fac_table = Table(fac_data, colWidths=[2.5*inch, 2.3*inch, 2.4*inch])
    fac_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_primary),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('PADDING', (0, 0), (-1, -1), 5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
    ]))
    elements.append(fac_table)
    elements.append(Spacer(1, 14))
    
    # Section 2: Service Shadow Analysis
    elements.append(Paragraph("2. Accessibility & Service Shadow Breakdown", h2_style))
    if grid is not None and "classification" in grid.columns:
        counts = grid["classification"].value_counts().to_dict()
        sh_count = counts.get("Service Shadow", 0)
        mod_count = counts.get("Moderate", 0)
        gd_count = counts.get("Good", 0)
        
        shadow_data = [
            ["Accessibility Tier", "Grid Cell Count", "Percentage of Study Area", "Intervention Priority"],
            ["Good", str(gd_count), f"{(gd_count/max(grid_count,1))*100:.1f}%", "Adequate Coverage"],
            ["Moderate", str(mod_count), f"{(mod_count/max(grid_count,1))*100:.1f}%", "Sub-optimal / Monitor"],
            ["Service Shadow", str(sh_count), f"{(sh_count/max(grid_count,1))*100:.1f}%", "High Priority Infrastructure Need"]
        ]
        
        sh_table = Table(shadow_data, colWidths=[2.0*inch, 1.4*inch, 1.8*inch, 2.0*inch])
        sh_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), c_primary),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('PADDING', (0, 0), (-1, -1), 5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('TEXTCOLOR', (0, 3), (0, 3), c_danger),
            ('FONTNAME', (0, 3), (0, 3), 'Helvetica-Bold'),
        ]))
        elements.append(sh_table)
    else:
        elements.append(Paragraph("Service shadow analysis has not been executed yet.", body_style))
    elements.append(Spacer(1, 14))
    
    # Section 3: Recommendations
    elements.append(Paragraph("3. Top Potentially Suitable Candidate Sites", h2_style))
    candidates = session_state.get("candidates")
    if candidates is not None and not candidates.empty:
        cand_data = [["Rank", "Site ID", "Coordinates", "Suitability Score", "Shadows Served"]]
        for i, row in candidates.head(5).iterrows():
            cand_data.append([
                f"Rank {i+1}",
                str(row.get("candidate_id", f"SITE_{i+1:03d}")),
                f"{row.get('latitude', 0.0):.4f}, {row.get('longitude', 0.0):.4f}",
                f"{row.get('suitability_score', 0.0):.1f}/100",
                str(row.get("shadow_grids_served", 0))
            ])
        c_table = Table(cand_data, colWidths=[1.0*inch, 1.3*inch, 2.3*inch, 1.4*inch, 1.2*inch])
        c_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), c_accent),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('PADDING', (0, 0), (-1, -1), 5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ]))
        elements.append(c_table)
    else:
        elements.append(Paragraph("No candidate sites generated yet.", body_style))
        
    elements.append(Spacer(1, 16))
    
    # Statutory Disclaimer
    elements.append(Paragraph("<b>Statutory & Regulatory Disclaimer:</b>", h2_style))
    elements.append(Paragraph(
        "GeoInsight AI provides decision-support analysis based on geometric spatial calculations and available open/uploaded datasets. "
        "Candidate locations represent mathematical suitability and do NOT constitute legal ownership verification, zoning clearance, "
        "environmental impact clearance, or statutory construction permission. All recommendations must undergo authoritative governmental "
        "and physical on-site validation prior to procurement or capital commitment.",
        disclaimer_style
    ))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
