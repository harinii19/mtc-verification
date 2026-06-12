import io
import os
import uuid
from PIL import Image
from pylibdmtx.pylibdmtx import encode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from pypdf import PdfReader, PdfWriter


# --------------------------------------------------
# Generate DataMatrix image from URL
# --------------------------------------------------
def generate_datamatrix(url: str) -> Image.Image:
    encoded = encode(url.encode("utf-8"))
    img = Image.frombytes("RGB", (encoded.width, encoded.height), encoded.pixels)
    return img


# --------------------------------------------------
# Create footer strip as a PDF page in memory
# --------------------------------------------------
def create_footer_pdf(
    po_number: str,
    heat_number: str,
    invoice_number: str,
    description: str,
    quantity: str,
    verify_url: str,
    page_width: float,
    page_height: float
) -> bytes:
    packet = io.BytesIO()

    c = canvas.Canvas(packet, pagesize=(page_width, page_height))

    footer_height = 25 * mm
    footer_y = 5 * mm

    # Footer background rectangle
    c.setFillColorRGB(0.95, 0.95, 0.95)
    c.setStrokeColorRGB(0.7, 0.7, 0.7)
    c.rect(
        10 * mm,
        footer_y,
        page_width - 20 * mm,
        footer_height,
        fill=1,
        stroke=1
    )

    # Footer text
    c.setFillColorRGB(0, 0, 0)
    c.setFont("Helvetica-Bold", 8)

    text_y_top = footer_y + footer_height - 6 * mm
    text_y_bottom = footer_y + 4 * mm

    # Left column
    c.drawString(12 * mm, text_y_top, f"PO No: {po_number}")
    c.drawString(12 * mm, text_y_bottom, f"Heat No: {heat_number}")

    # Middle column
    c.drawString(60 * mm, text_y_top, f"Invoice: {invoice_number}")
    c.drawString(60 * mm, text_y_bottom, f"Qty: {quantity}")

    # Right of middle
    c.setFont("Helvetica", 8)
    c.drawString(110 * mm, text_y_top, f"Desc: {description[:40]}")
    c.drawString(110 * mm, text_y_bottom, "Wootz Metal Solutions India Pvt Ltd")

    # DataMatrix code
    dm_img = generate_datamatrix(verify_url)
    dm_size = 20 * mm

    # Save DataMatrix as temp image
    temp_dm_path = f"storage/temp_dm_{uuid.uuid4()}.png"
    os.makedirs("storage", exist_ok=True)
    dm_img.save(temp_dm_path)

    # Place DataMatrix on the right side of footer
    c.drawImage(
        temp_dm_path,
        page_width - 35 * mm,
        footer_y + 2 * mm,
        width=dm_size,
        height=dm_size
    )

    os.remove(temp_dm_path)

    c.save()
    packet.seek(0)
    return packet.read()


# --------------------------------------------------
# Stamp footer on every page of the PDF
# --------------------------------------------------
def stamp_pdf(
    input_path: str,
    output_path: str,
    po_number: str,
    heat_number: str,
    invoice_number: str,
    description: str,
    quantity: str,
    verify_url: str
):
    reader = PdfReader(input_path)
    writer = PdfWriter()

    for page in reader.pages:
        page_width = float(page.mediabox.width)
        page_height = float(page.mediabox.height)

        # Create footer for this page
        footer_bytes = create_footer_pdf(
            po_number=po_number,
            heat_number=heat_number,
            invoice_number=invoice_number,
            description=description,
            quantity=str(quantity),
            verify_url=verify_url,
            page_width=page_width,
            page_height=page_height
        )

        # Merge footer onto page
        footer_reader = PdfReader(io.BytesIO(footer_bytes))
        footer_page = footer_reader.pages[0]
        page.merge_page(footer_page)
        writer.add_page(page)

    # Save attested PDF
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "wb") as f:
        writer.write(f)