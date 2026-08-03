"""
PDF Report Generation for Brain Tumor Detection Results
"""

import os
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from PIL import Image


def generate_pdf_report(prediction_result, image_path, heatmap_path=None, output_path=None):
    """
    Generate comprehensive PDF report of tumor detection analysis
    
    Args:
        prediction_result: Dict with prediction data:
            - tumor_type: Tumor class (No Tumor, Glioma, Meningioma, Pituitary)
            - confidence: Confidence percentage
            - all_predictions: Dict with all class probabilities
        image_path: Path to uploaded MRI image
        heatmap_path: Path to Grad-CAM heatmap image (optional)
        output_path: Where to save PDF (optional)
    
    Returns:
        PDF file path or BytesIO object
    """
    
    # Create output directory
    if output_path is None:
        pdf_dir = 'static/reports'
        os.makedirs(pdf_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(pdf_dir, f"Report_{timestamp}.pdf")
    
    # Create PDF
    pdf_buffer = BytesIO() if output_path is None else output_path
    doc = SimpleDocTemplate(
        pdf_buffer if isinstance(pdf_buffer, BytesIO) else output_path,
        pagesize=letter,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch
    )
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#667eea'),
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#667eea'),
        spaceAfter=10,
        spaceBefore=10,
        fontName='Helvetica-Bold'
    )
    
    normal_style = styles['Normal']
    
    # Build PDF content
    story = []
    
    # Title
    story.append(Paragraph("Brain Tumor Detection Report", title_style))
    story.append(Spacer(1, 0.2 * inch))
    
    # Disclaimer
    disclaimer_text = """
    <b>DISCLAIMER:</b> This report is for informational purposes only and is not a clinical diagnosis. 
    Please consult a qualified medical professional for any official diagnosis or treatment recommendation.
    """
    story.append(Paragraph(disclaimer_text, styles['Normal']))
    story.append(Spacer(1, 0.2 * inch))
    
    # Report Info
    report_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    story.append(Paragraph(f"<b>Report Generated:</b> {report_date}", normal_style))
    story.append(Spacer(1, 0.1 * inch))
    
    # Patient Information
    story.append(Paragraph("Patient Information", heading_style))
    patient_name = prediction_result.get('patient_name', '')
    patient_age = prediction_result.get('patient_age', '')
    patient_data = [
        ['Patient Name', patient_name or 'N/A'],
        ['Age', patient_age or 'N/A'],
    ]
    patient_table = Table(patient_data, colWidths=[2.5*inch, 3.5*inch])
    patient_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e5e7eb')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    story.append(patient_table)
    story.append(Spacer(1, 0.2 * inch))
    
    # Prediction Results Section
    story.append(Paragraph("Analysis Results", heading_style))
    
    # Create results table
    results_data = [
        ['Tumor Type', prediction_result.get('tumor_type', 'N/A')],
        ['Confidence Score', f"{prediction_result.get('confidence', 0):.2f}%"],
    ]
    
    results_table = Table(results_data, colWidths=[2.5*inch, 3.5*inch])
    results_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e5e7eb')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    
    story.append(results_table)
    story.append(Spacer(1, 0.2 * inch))
    
    # Class Probabilities
    if 'all_predictions' in prediction_result:
        story.append(Paragraph("📈 Class Probabilities", heading_style))
        
        prob_data = [['Tumor Class', 'Probability']]
        for tumor_class, prob in prediction_result['all_predictions'].items():
            prob_data.append([tumor_class, f"{prob*100:.2f}%"])
        
        prob_table = Table(prob_data, colWidths=[3*inch, 3*inch])
        prob_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4f6')])
        ]))
        
        story.append(prob_table)
        story.append(Spacer(1, 0.3 * inch))
    
    # Add images
    story.append(PageBreak())
    story.append(Paragraph("🖼️ Medical Images", heading_style))
    
    # Original MRI Image
    if os.path.exists(image_path):
        story.append(Paragraph("<b>Original MRI Scan:</b>", normal_style))
        try:
            img = RLImage(image_path, width=4*inch, height=3*inch)
            story.append(img)
            story.append(Spacer(1, 0.2 * inch))
        except Exception as e:
            story.append(Paragraph(f"<i>Could not load image: {image_path}</i>", normal_style))
    
    # Heatmap Image
    if heatmap_path and os.path.exists(heatmap_path):
        story.append(Paragraph("<b>Grad-CAM Heatmap (Model Focus Areas):</b>", normal_style))
        try:
            heatmap_img = RLImage(heatmap_path, width=4*inch, height=3*inch)
            story.append(heatmap_img)
        except Exception as e:
            story.append(Paragraph(f"<i>Could not load heatmap: {heatmap_path}</i>", normal_style))
    
    story.append(Spacer(1, 0.3 * inch))
    
    # Footer
    story.append(Spacer(1, 0.2 * inch))
    footer_text = """
    <b>Note:</b> This report is generated from the uploaded image and prediction results. 
    For formal diagnosis and treatment, please consult a qualified medical professional.
    """
    story.append(Paragraph(footer_text, styles['Normal']))
    
    # Build PDF
    if isinstance(pdf_buffer, BytesIO):
        doc.build(story)
        pdf_buffer.seek(0)
        return pdf_buffer
    else:
        doc.build(story)
        return output_path


def save_report_metadata(prediction_result, image_filename, report_data):
    """
    Save report metadata to JSON for tracking
    
    Args:
        prediction_result: Prediction data
        image_filename: Uploaded image filename
        report_data: Report metadata dict
    """
    import json
    
    metadata = {
        'timestamp': datetime.now().isoformat(),
        'image_file': image_filename,
        'prediction': prediction_result,
        'report_path': report_data.get('report_path'),
        'heatmap_path': report_data.get('heatmap_path')
    }
    
    # Save to reports log
    reports_dir = 'static/reports'
    os.makedirs(reports_dir, exist_ok=True)
    metadata_file = os.path.join(reports_dir, 'metadata.json')
    
    try:
        with open(metadata_file, 'a') as f:
            f.write(json.dumps(metadata) + '\n')
    except Exception as e:
        print(f"Error saving report metadata: {e}")
