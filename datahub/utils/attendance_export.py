from io import BytesIO
from datetime import datetime

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

import xlsxwriter

def generate_attendance_pdf(sessions, filters=None):
    """Generate PDF report for attendance sessions"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    title = Paragraph("Attendance Report - TC Kalabu", title_style)
    elements.append(title)
    
    # Report Info
    info_style = ParagraphStyle(
        'Info',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=20,
        alignment=TA_CENTER
    )
    
    report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    info = Paragraph(f"Generated on: {report_date}", info_style)
    elements.append(info)
    
    # Filters info if any
    if filters:
        filter_text = []
        
        if filters.get('valenilotu'):
            try:
                from datahub.models import Valenilotu
                church = Valenilotu.objects.get(pk=filters['valenilotu'])
                filter_text.append(f"Church: {church.valenilotu}")
            except:
                pass
                
        if filters.get('service_type'):
            service_choices = dict(filters.get('service_choices', []))
            service_label = service_choices.get(filters['service_type'], filters['service_type'])
            filter_text.append(f"Service: {service_label}")
            
        if filters.get('date_from'):
            filter_text.append(f"From: {filters['date_from']}")
            
        if filters.get('date_to'):
            filter_text.append(f"To: {filters['date_to']}")
        
        if filter_text:
            filter_para = Paragraph(f"Filters: {' | '.join(filter_text)}", info_style)
            elements.append(filter_para)
    
    elements.append(Spacer(1, 0.3 * inch))
    
    # Summary Statistics
    total_sessions = len(sessions)
    total_attendance = sum(s.attendance_count for s in sessions)
    total_visitors = sum(s.visitor_count for s in sessions)
    avg_attendance = total_attendance / total_sessions if total_sessions > 0 else 0
    
    summary_data = [
        ['Total Sessions', 'Total Attendance', 'Total Visitors', 'Avg Attendance'],
        [str(total_sessions), str(total_attendance), str(total_visitors), f'{avg_attendance:.1f}']
    ]
    
    summary_table = Table(summary_data, colWidths=[2*inch, 2*inch, 2*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#eff6ff')),
        ('FONTSIZE', (0, 1), (-1, -1), 11),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    
    elements.append(summary_table)
    elements.append(Spacer(1, 0.5 * inch))
    
    # Sessions Detail Table
    detail_title = Paragraph("Sessions Detail", styles['Heading2'])
    elements.append(detail_title)
    elements.append(Spacer(1, 0.2 * inch))
    
    # Table header
    data = [['Date', 'Church', 'Service', 'Members', 'Visitors', 'Total', 'Eligible', '%']]
    
    # Table rows
    for session in sessions:
        data.append([
            session.date.strftime('%d %b %Y'),
            session.valenilotu.valenilotu[:20],
            session.get_service_type_display()[:15],
            str(session.attendance_count),
            str(session.visitor_count),
            str(session.attendance_count + session.visitor_count),
            str(session.get_total_eligible_members()),
            f"{session.get_attendance_percentage()}%"
        ])
    
    # Totals row
    total_eligible = sum(s.get_total_eligible_members() for s in sessions)
    overall_percentage = (total_attendance / total_eligible * 100) if total_eligible > 0 else 0
    
    data.append([
        'TOTAL',
        '',
        '',
        str(total_attendance),
        str(total_visitors),
        str(total_attendance + total_visitors),
        str(total_eligible),
        f"{overall_percentage:.1f}%"
    ])
    
    # Create table
    col_widths = [1*inch, 1.8*inch, 1.3*inch, 0.8*inch, 0.8*inch, 0.8*inch, 0.8*inch, 0.7*inch]
    detail_table = Table(data, colWidths=col_widths)
    detail_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        # Totals row styling
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#dbeafe')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 10),
    ]))
    
    elements.append(detail_table)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer


def generate_attendance_excel(sessions, filters=None):
    """Generate Excel report for attendance sessions"""
    output = BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    
    # Formats
    header_format = workbook.add_format({
        'bold': True,
        'bg_color': '#1e40af',
        'font_color': 'white',
        'align': 'center',
        'valign': 'vcenter',
        'border': 1
    })
    
    total_format = workbook.add_format({
        'bold': True,
        'bg_color': '#dbeafe',
        'align': 'center',
        'border': 1
    })
    
    data_format = workbook.add_format({
        'align': 'center',
        'border': 1
    })
    
    percent_format = workbook.add_format({
        'align': 'center',
        'border': 1,
        'num_format': '0.0"%"'
    })
    
    # Summary Sheet
    summary_sheet = workbook.add_worksheet('Summary')
    summary_sheet.set_column('A:D', 20)
    
    # Title
    title_format = workbook.add_format({
        'bold': True,
        'font_size': 16,
        'font_color': '#1e40af',
        'align': 'center'
    })
    
    summary_sheet.merge_range('A1:D1', 'Attendance Report - TC Kalabu', title_format)
    summary_sheet.write('A2', f'Generated: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}')
    
    # Filters
    row = 3
    if filters:
        if filters.get('valenilotu'):
            try:
                from datahub.models import Valenilotu
                church = Valenilotu.objects.get(pk=filters['valenilotu'])
                summary_sheet.write(row, 0, f"Church: {church.valenilotu}")
                row += 1
            except:
                pass
                
        if filters.get('service_type'):
            summary_sheet.write(row, 0, f"Service: {filters['service_type']}")
            row += 1
            
        if filters.get('date_from'):
            summary_sheet.write(row, 0, f"From: {filters['date_from']}")
            row += 1
            
        if filters.get('date_to'):
            summary_sheet.write(row, 0, f"To: {filters['date_to']}")
            row += 1
    
    row += 1
    
    # Summary stats
    total_sessions = len(sessions)
    total_attendance = sum(s.attendance_count for s in sessions)
    total_visitors = sum(s.visitor_count for s in sessions)
    avg_attendance = total_attendance / total_sessions if total_sessions > 0 else 0
    
    summary_sheet.write(row, 0, 'Total Sessions', header_format)
    summary_sheet.write(row, 1, 'Total Attendance', header_format)
    summary_sheet.write(row, 2, 'Total Visitors', header_format)
    summary_sheet.write(row, 3, 'Avg Attendance', header_format)
    row += 1
    
    summary_sheet.write(row, 0, total_sessions, data_format)
    summary_sheet.write(row, 1, total_attendance, data_format)
    summary_sheet.write(row, 2, total_visitors, data_format)
    summary_sheet.write(row, 3, avg_attendance, data_format)
    
    # Detail Sheet
    detail_sheet = workbook.add_worksheet('Sessions Detail')
    detail_sheet.set_column('A:A', 12)  # Date
    detail_sheet.set_column('B:B', 25)  # Church
    detail_sheet.set_column('C:C', 18)  # Service
    detail_sheet.set_column('D:H', 12)  # Numbers
    
    # Headers
    headers = ['Date', 'Church', 'Service Type', 'Members', 'Visitors', 'Total', 'Eligible', 'Percentage']
    for col, header in enumerate(headers):
        detail_sheet.write(0, col, header, header_format)
    
    # Data rows
    row = 1
    for session in sessions:
        detail_sheet.write(row, 0, session.date.strftime('%d %b %Y'), data_format)
        detail_sheet.write(row, 1, session.valenilotu.valenilotu, data_format)
        detail_sheet.write(row, 2, session.get_service_type_display(), data_format)
        detail_sheet.write(row, 3, session.attendance_count, data_format)
        detail_sheet.write(row, 4, session.visitor_count, data_format)
        detail_sheet.write(row, 5, session.attendance_count + session.visitor_count, data_format)
        detail_sheet.write(row, 6, session.get_total_eligible_members(), data_format)
        detail_sheet.write(row, 7, session.get_attendance_percentage() / 100, percent_format)
        row += 1
    
    # Totals row
    total_eligible = sum(s.get_total_eligible_members() for s in sessions)
    overall_percentage = (total_attendance / total_eligible) if total_eligible > 0 else 0
    
    detail_sheet.write(row, 0, 'TOTAL', total_format)
    detail_sheet.write(row, 1, '', total_format)
    detail_sheet.write(row, 2, '', total_format)
    detail_sheet.write(row, 3, total_attendance, total_format)
    detail_sheet.write(row, 4, total_visitors, total_format)
    detail_sheet.write(row, 5, total_attendance + total_visitors, total_format)
    detail_sheet.write(row, 6, total_eligible, total_format)
    detail_sheet.write(row, 7, overall_percentage, percent_format)
    
    workbook.close()
    output.seek(0)
    return output