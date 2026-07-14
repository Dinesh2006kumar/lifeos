import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, String, Line

def generate_report_pdf(user, report_type, start_date, end_date, completion_rate, score, best_habit, worst_habit, study_hours):
    """
    Generate a PDF report using ReportLab and return it as a byte stream.
    """
    buffer = io.BytesIO()
    
    # Page setup
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=colors.HexColor('#1e1b4b'), # Deep Indigo
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        textColor=colors.HexColor('#475569'), # Slate
        spaceAfter=20
    )
    
    h1_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        textColor=colors.HexColor('#1e1b4b'),
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#334155'),
        spaceAfter=8
    )
    
    body_bold = ParagraphStyle(
        'BodyTextBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    
    story = []
    
    # 1. Header Section
    story.append(Paragraph("LifeOS - Productivity Report", title_style))
    date_range_str = f"{start_date.strftime('%B %d, %Y')} to {end_date.strftime('%B %d, %Y')}"
    story.append(Paragraph(f"<b>Type:</b> {report_type} Report | <b>Period:</b> {date_range_str} | <b>User:</b> {user.username}", subtitle_style))
    story.append(Spacer(1, 10))
    
    # 2. Key Metrics Table
    story.append(Paragraph("Key Metrics Summary", h1_style))
    
    # Formatted values
    completion_str = f"{int(completion_rate)}%"
    score_str = f"{score} XP"
    study_hours_str = f"{study_hours:.1f} hrs"
    
    # Table data
    data = [
        [Paragraph("<b>Metric</b>", body_bold), Paragraph("<b>Value</b>", body_bold), Paragraph("<b>Summary</b>", body_bold)],
        [Paragraph("Productivity Score", body_style), Paragraph(score_str, body_style), Paragraph("Total XP gained during this period", body_style)],
        [Paragraph("Completion Rate", body_style), Paragraph(completion_str, body_style), Paragraph("Percentage of tasks/habits completed", body_style)],
        [Paragraph("Study Investment", body_style), Paragraph(study_hours_str, body_style), Paragraph("Total time spent on study tracking topics", body_style)]
    ]
    
    metrics_table = Table(data, colWidths=[150, 100, 270])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f1f5f9')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0f172a')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('TOPPADDING', (0,0), (-1,0), 8),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#ffffff')),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#e2e8f0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,1), (-1,-1), 6),
        ('BOTTOMPADDING', (0,1), (-1,-1), 6),
    ]))
    
    story.append(metrics_table)
    story.append(Spacer(1, 15))
    
    # 3. Habit Performance Section
    story.append(Paragraph("Habit Tracker Performance", h1_style))
    
    habit_data = [
        [Paragraph("<b>Habit Insight</b>", body_bold), Paragraph("<b>Habit Name</b>", body_bold), Paragraph("<b>Details</b>", body_bold)],
        [Paragraph("Best Performing Habit", body_style), Paragraph(best_habit or "None", body_style), Paragraph("Habit with the highest completion frequency", body_style)],
        [Paragraph("Area for Improvement", body_style), Paragraph(worst_habit or "None", body_style), Paragraph("Habit with the lowest completion frequency", body_style)]
    ]
    
    habit_table = Table(habit_data, colWidths=[150, 150, 220])
    habit_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f1f5f9')),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#e2e8f0')),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(habit_table)
    story.append(Spacer(1, 20))
    
    # 4. Progress Visualization (Simple Bar Chart drawing)
    story.append(Paragraph("Visual Goal Completion", h1_style))
    story.append(Paragraph("A representation of your daily goals/habits completed vs total planned.", body_style))
    
    # Draw progress bar in canvas
    drawing = Drawing(520, 40)
    # Background bar (grey)
    drawing.add(Rect(0, 10, 520, 20, fillColor=colors.HexColor('#e2e8f0'), strokeColor=None))
    # Foreground bar (blue) based on completion rate
    fill_width = int(520 * (completion_rate / 100.0))
    if fill_width > 0:
        drawing.add(Rect(0, 10, fill_width, 20, fillColor=colors.HexColor('#3b82f6'), strokeColor=None))
    
    # Add text label
    drawing.add(String(245, 15, f"{int(completion_rate)}% Completed", fontName="Helvetica-Bold", fontSize=10, fillColor=colors.HexColor('#1e293b')))
    
    story.append(drawing)
    story.append(Spacer(1, 30))
    
    # Footer disclaimer
    story.append(Paragraph("<i>Generated by LifeOS Personal Productivity Platform. Keep pushing towards your goals!</i>", body_style))
    
    # Build document
    doc.build(story)
    
    buffer.seek(0)
    return buffer
