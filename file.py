import json
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

def generate_dynamic_pdf(json_data, output_filename="report.pdf"):
    """
    Generates a PDF from JSON data using ReportLab.
    """
    # 1. Parse Input Data
    try:
        data = json.loads(json_data)
    except json.JSONDecodeError:
        print("Error: Invalid JSON data provided.")
        return

    # 2. Setup Document & Styles
    doc = SimpleDocTemplate(output_filename, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    # 3. Add Header/Title
    title = data.get("document_title", "Automated Report")
    elements.append(Paragraph(title, styles['Title']))
    elements.append(Spacer(1, 20))

    # 4. Add Dynamic Text Content
    description = data.get("description", "")
    if description:
        elements.append(Paragraph(description, styles['Normal']))
        elements.append(Spacer(1, 20))

    # 5. Add Dynamic Table (if data exists)
    table_data = data.get("table_items", [])
    if table_data:
        # Extract headers from the first dictionary keys
        headers = list(table_data[0].keys())
        # Format for ReportLab: List of Lists
        formatted_table = [headers] 
        
        for item in table_data:
            row = [str(item.get(key, "")) for key in headers]
            formatted_table.append(row)

        # Style the table
        t = Table(formatted_table)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(t)

    # 6. Build the PDF
    try:
        doc.build(elements)
        print(f"Success! PDF saved as {output_filename}")
    except Exception as e:
        print(f"Failed to generate PDF: {e}")

# --- Test the Script ---
if __name__ == "__main__":
    sample_json = """
    {
        "document_title": "Monthly Sales Invoice",
        "description": "This document was dynamically generated using Python.",
        "table_items": [
            {"Item": "Web Hosting", "Qty": 1, "Price": "$15.00"},
            {"Item": "Domain Registration", "Qty": 2, "Price": "$24.00"},
            {"Item": "SSL Certificate", "Qty": 1, "Price": "$50.00"}
        ]
    }
    """
    generate_dynamic_pdf(sample_json, "dynamic_invoice.pdf")