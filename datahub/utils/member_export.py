import io
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import cm

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter


# ==========================
# PDF EXPORT
# ==========================
def generate_members_pdf(church, members, table_name):
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()
    elements = []

    # Add Church Logo (optional)
    try:
        if church.logo and church.logo.path:
            logo = Image(church.logo.path, width=4*cm, height=4*cm)
            logo.hAlign = 'CENTER'
            elements.append(logo)
            elements.append(Spacer(1, 12))
    except Exception:
        pass  # skip if no logo

    # Title
    elements.append(Paragraph(f"{church.valenilotu}", styles['Title']))
    elements.append(Paragraph(table_name, styles['Heading2']))
    elements.append(Spacer(1, 12))

    # Table data
    data = [["No", "Yaca", "Gender", "Birthday", "Phone"]]

    for i, member in enumerate(members, 1):
        data.append([
            i,
            member.yaca_ni_vavakoso or "",
            getattr(member, 'tagane_se_yalewa', ""),
            str(member.date_of_birth) if getattr(member, 'date_of_birth', None) else "",
            getattr(member, 'phone', "")
        ])

    table = Table(data, repeatRows=1, hAlign='CENTER', colWidths=[2*cm, 6*cm, 3*cm, 3*cm, 4*cm])

    table_style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#4F81BD")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.whitesmoke, colors.lightgrey])
    ])
    table.setStyle(table_style)

    elements.append(table)

    doc.build(elements)
    buffer.seek(0)

    return HttpResponse(buffer, content_type='application/pdf')


# ==========================
# EXCEL EXPORT
# ==========================
def generate_members_excel(church, members, table_name):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Members"

    # ====================
    # Church Header
    # ====================
    ws.merge_cells('A1:E1')
    ws['A1'] = church.valenilotu
    ws['A1'].font = Font(size=16, bold=True, color="000080")
    ws['A1'].alignment = Alignment(horizontal='center')

    ws.merge_cells('A2:E2')
    ws['A2'] = table_name
    ws['A2'].font = Font(size=14, bold=True)
    ws['A2'].alignment = Alignment(horizontal='center')

    # ====================
    # Table Header
    # ====================
    headers = ["No", "Yaca", "Gender", "Birthday", "Phone"]
    header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col_num, value=header)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')

    # ====================
    # Table Data
    # ====================
    for i, member in enumerate(members, 1):
        ws.cell(row=4 + i, column=1, value=i)
        ws.cell(row=4 + i, column=2, value=member.yaca_ni_vavakoso or "")
        ws.cell(row=4 + i, column=3, value=getattr(member, 'tagane_se_yalewa', ""))
        ws.cell(row=4 + i, column=4, value=str(member.date_of_birth) if getattr(member, 'date_of_birth', None) else "")
        ws.cell(row=4 + i, column=5, value=getattr(member, 'phone', ""))

    # ====================
    # Total Members
    # ====================
    total_row = 5 + len(members)
    ws.merge_cells(start_row=total_row, start_column=1, end_row=total_row, end_column=5)
    ws.cell(row=total_row, column=1, value=f"Total Members: {len(members)}").alignment = Alignment(horizontal='right')
    ws.cell(row=total_row, column=1).font = Font(bold=True)

    # ====================
    # Adjust Column Widths
    # ====================
    for col in ws.columns:
        max_length = 0
        column = col[0].column
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[get_column_letter(column)].width = max_length + 2

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    return HttpResponse(
        buffer,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
