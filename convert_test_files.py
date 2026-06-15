from docx import Document
from fpdf import FPDF
import os

def create_docx():
    """Create a DOCX file from the text file."""
    doc = Document()
    with open('test.txt', 'r') as file:
        for line in file:
            doc.add_paragraph(line.strip())
    doc.save('test.docx')
    print("Created test.docx")

def create_pdf():
    """Create a PDF file from the text file."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    with open('test.txt', 'r') as file:
        for line in file:
            pdf.cell(0, 10, line.strip(), ln=True)
    
    pdf.output('test.pdf')
    print("Created test.pdf")

if __name__ == "__main__":
    # Create test files
    create_docx()
    create_pdf()
    
    # Copy text file to DOC format
    os.system('cp test.txt test.doc')
    print("Created test.doc") 