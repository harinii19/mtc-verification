# import io
# import os
# import uuid
# from PIL import Image
# from pylibdmtx.pylibdmtx import encode
# from reportlab.pdfgen import canvas
# from reportlab.lib.pagesizes import A4
# from reportlab.lib.units import mm
# from pypdf import PdfReader, PdfWriter


# # --------------------------------------------------
# # Generate DataMatrix image from URL
# # --------------------------------------------------
# def generate_datamatrix(url: str) -> Image.Image:
#     encoded = encode(url.encode("utf-8"))
#     img = Image.frombytes("RGB", (encoded.width, encoded.height), encoded.pixels)
#     return img


# # --------------------------------------------------
# # Create footer strip as a PDF page in memory
# # --------------------------------------------------
# def create_footer_pdf(
#     po_number: str,
#     heat_number: str,
#     invoice_number: str,
#     description: str,
#     quantity: str,
#     verify_url: str,
#     page_width: float,
#     page_height: float
# ) -> bytes:
#     packet = io.BytesIO()

#     c = canvas.Canvas(packet, pagesize=(page_width, page_height))

#     footer_height = 25 * mm
#     footer_y = 5 * mm

#     # Footer background rectangle
#     c.setFillColorRGB(0.95, 0.95, 0.95)
#     c.setStrokeColorRGB(0.7, 0.7, 0.7)
#     c.rect(
#         10 * mm,
#         footer_y,
#         page_width - 20 * mm,
#         footer_height,
#         fill=1,
#         stroke=1
#     )

#     # Footer text
#     c.setFillColorRGB(0, 0, 0)
#     c.setFont("Helvetica-Bold", 8)

#     text_y_top = footer_y + footer_height - 6 * mm
#     text_y_bottom = footer_y + 4 * mm

#     # Left column
#     c.drawString(12 * mm, text_y_top, f"PO No: {po_number}")
#     c.drawString(12 * mm, text_y_bottom, f"Heat No: {heat_number}")

#     # Middle column
#     c.drawString(60 * mm, text_y_top, f"Invoice: {invoice_number}")
#     c.drawString(60 * mm, text_y_bottom, f"Qty: {quantity}")

#     # Right of middle
#     c.setFont("Helvetica", 8)
#     c.drawString(110 * mm, text_y_top, f"Desc: {description[:40]}")
#     c.drawString(110 * mm, text_y_bottom, "Wootz Metal Solutions India Pvt Ltd")

#     # DataMatrix code
#     dm_img = generate_datamatrix(verify_url)
#     dm_size = 20 * mm

#     # Save DataMatrix as temp image
#     temp_dm_path = f"storage/temp_dm_{uuid.uuid4()}.png"
#     os.makedirs("storage", exist_ok=True)
#     dm_img.save(temp_dm_path)

#     # Place DataMatrix on the right side of footer
#     c.drawImage(
#         temp_dm_path,
#         page_width - 35 * mm,
#         footer_y + 2 * mm,
#         width=dm_size,
#         height=dm_size
#     )

#     os.remove(temp_dm_path)

#     c.save()
#     packet.seek(0)
#     return packet.read()


# # --------------------------------------------------
# # Stamp footer on every page of the PDF
# # --------------------------------------------------
# def stamp_pdf(
#     input_path: str,
#     output_path: str,
#     po_number: str,
#     heat_number: str,
#     invoice_number: str,
#     description: str,
#     quantity: str,
#     verify_url: str
# ):
#     reader = PdfReader(input_path)
#     writer = PdfWriter()

#     for page in reader.pages:
#         page_width = float(page.mediabox.width)
#         page_height = float(page.mediabox.height)

#         # Create footer for this page
#         footer_bytes = create_footer_pdf(
#             po_number=po_number,
#             heat_number=heat_number,
#             invoice_number=invoice_number,
#             description=description,
#             quantity=str(quantity),
#             verify_url=verify_url,
#             page_width=page_width,
#             page_height=page_height
#         )

#         # Merge footer onto page
#         footer_reader = PdfReader(io.BytesIO(footer_bytes))
#         footer_page = footer_reader.pages[0]
#         page.merge_page(footer_page)
#         writer.add_page(page)

#     # Save attested PDF
#     os.makedirs(os.path.dirname(output_path), exist_ok=True)
#     with open(output_path, "wb") as f:
#         writer.write(f)

# .................
# pdf_stamper.py
import io
from typing import List, Dict
from PIL import Image
import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader, PdfWriter, PageObject, Transformation
import os as _os
ASSETS_DIR = _os.path.join(_os.path.dirname(__file__), "..", "assets")
LOGO_PATH = _os.path.join(ASSETS_DIR, "logo_wo_bg.png")
STAMP_PATH = _os.path.join(ASSETS_DIR, "wootz_verified_stamp_2.png")


# --------------------------------------------------
# Generate QR code image from URL
# --------------------------------------------------
def generate_qrcode(url: str) -> Image.Image:
    qr = qrcode.QRCode(
        version=None,  # auto-size based on data length
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white").convert("RGB")


def _draw_qrcode(c, url, x, y, size):
    qr_img = generate_qrcode(url)
    buf = io.BytesIO()
    qr_img.save(buf, format="PNG")
    buf.seek(0)
    c.drawImage(ImageReader(buf), x, y, width=size, height=size)

def _draw_label_value(c, x, y, label, value, label_font="Times-Bold", value_font="Times-Roman", size=7.5):
    """Draws 'Label: ' in bold then the value in regular weight, right after it."""
    c.setFont(label_font, size)
    c.drawString(x, y, label)
    label_width = c.stringWidth(label, label_font, size)
    c.setFont(value_font, size)
    c.drawString(x + label_width, y, str(value))
# .................


# # --------------------------------------------------
# # Common footer — every page gets this regardless of attestation_mode
# # Customer Name, PO No, Invoice No, QC stamp, DataMatrix
# # --------------------------------------------------
# def create_common_footer_pdf(
#     customer_name: str,
#     customer_po_no: str,
#     invoice_no: str,
#     verify_url: str,
#     page_width: float,
#     page_height: float
# ) -> bytes:
#     packet = io.BytesIO()
#     c = canvas.Canvas(packet, pagesize=(page_width, page_height))

#     footer_height = min(page_height * 0.08, 70)
#     footer_y = 0

#     c.setFillColorRGB(0.95, 0.95, 0.95)
#     c.setStrokeColorRGB(0.7, 0.7, 0.7)
#     c.rect(0, footer_y, page_width, footer_height, fill=1, stroke=1)

#     text_y_top = footer_y + footer_height * 0.65
#     text_y_bottom = footer_y + footer_height * 0.25

#     c.setFillColorRGB(0, 0, 0)
#     c.setFont("Helvetica-Bold", 7)
#     c.drawString(8, text_y_top, f"Customer: {customer_name}")
#     c.drawString(8, text_y_bottom, f"PO No: {customer_po_no}")

#     c.drawString(page_width * 0.35, text_y_top, f"Invoice: {invoice_no}")
#     c.drawString(page_width * 0.35, text_y_bottom, "QC Verified — Wootz Metal Solutions")

#     c.setFont("Helvetica", 6)
#     c.drawString(page_width * 0.65, text_y_top, "Authorised Signatory")
#     c.drawString(page_width * 0.65, text_y_bottom, "Wootz Metal Solutions India Pvt Ltd")

#     qr_size = footer_height * 0.85
#     _draw_qrcode(
#         c, verify_url,
#         page_width - qr_size - 8,
#         footer_y + (footer_height - qr_size) / 2,
#         qr_size
#     )

#     c.save()
#     packet.seek(0)
#     return packet.read()


# # --------------------------------------------------
# # Item-specific stamp strip — only used in "item_specific" mode,
# # placed directly above the common footer, only on that item's pages
# # --------------------------------------------------
# def create_item_stamp_pdf(
#     item: Dict,
#     page_width: float,
#     page_height: float,
#     footer_height: float
# ) -> bytes:
#     packet = io.BytesIO()
#     c = canvas.Canvas(packet, pagesize=(page_width, page_height))

#     strip_height = min(page_height * 0.06, 50)
#     strip_y = footer_height  # sits right above the common footer

#     c.setFillColorRGB(0.92, 0.96, 1.0)
#     c.setStrokeColorRGB(0.6, 0.7, 0.85)
#     c.rect(0, strip_y, page_width, strip_height, fill=1, stroke=1)

#     text_y_top = strip_y + strip_height * 0.65
#     text_y_bottom = strip_y + strip_height * 0.2

#     c.setFillColorRGB(0, 0, 0)
#     c.setFont("Helvetica-Bold", 7)

#     sku = item.get("wootz_sku") or ""
#     desc = (item.get("wootz_item_desc") or "")[:30]
#     c.drawString(8, text_y_top, f"SKU: {sku} — {desc}")
#     c.drawString(8, text_y_bottom, f"Heat No: {item.get('heat_no','')}   Lot No: {item.get('lot_no','')}")

#     c.setFont("Helvetica", 6)
#     c.drawString(page_width * 0.45, text_y_top, f"Qty: {item.get('qty_supplied','')} {item.get('uom','')}")
#     c.drawString(page_width * 0.45, text_y_bottom, f"Serial No: {item.get('unique_serial_no','')}")

#     c.drawString(page_width * 0.75, text_y_top, f"PO Line: {item.get('po_line_no','')}")
#     c.drawString(page_width * 0.75, text_y_bottom, f"Cust Part No: {item.get('customer_part_no','')}")

#     c.save()
#     packet.seek(0)
#     return packet.read()

# --------------------------------------------------
# Single unified footer — combines common fields + (optionally) item fields
# into ONE band, instead of two stacked rectangles.
# --------------------------------------------------
# def create_footer_pdf(
#     customer_name: str,
#     customer_po_no: str,
#     invoice_no: str,
#     verify_url: str,
#     page_width: float,
#     page_height: float,
#     item: Dict = None  # None => common-footer-only row; dict => adds item row
# ) -> bytes:
#     packet = io.BytesIO()
#     c = canvas.Canvas(packet, pagesize=(page_width, page_height))

#     # Taller when there's an item row, shorter when there isn't
#     footer_height = min(page_height * (0.10 if item else 0.07), 90 if item else 65)
#     footer_y = 0

#     c.setFillColorRGB(0.95, 0.95, 0.95)
#     c.setStrokeColorRGB(0.7, 0.7, 0.7)
#     c.rect(0, footer_y, page_width, footer_height, fill=1, stroke=1)

#     qr_size = footer_height * 0.85
#     text_area_width = page_width - qr_size - 20  # leave room for QR on the right

#     if item:
#         # Two rows: common fields on top, item fields below
#         row1_y = footer_y + footer_height * 0.72
#         row2_y = footer_y + footer_height * 0.30

#         c.setFillColorRGB(0, 0, 0)
#         c.setFont("Times-Bold", 7)
#         c.drawString(8, row1_y, f"Customer: {customer_name}")
#         c.drawString(text_area_width * 0.35, row1_y, f"PO No: {customer_po_no}")
#         c.drawString(text_area_width * 0.62, row1_y, f"Invoice: {invoice_no}")

#         c.setFont("Times-Roman", 6)
#         c.drawString(text_area_width * 0.85, row1_y, "QC Verified — Wootz Metal Solutions")

#         sku = item.get("wootz_sku") or ""
#         desc = (item.get("wootz_item_desc") or "")[:25]
#         c.setFont("Times-Bold", 7)
#         c.drawString(8, row2_y, f"SKU: {sku} — {desc}")
#         c.drawString(text_area_width * 0.35, row2_y, f"Heat/Lot: {item.get('heat_no','')}/{item.get('lot_no','')}")
#         c.drawString(text_area_width * 0.62, row2_y, f"Qty: {item.get('qty_supplied','')} {item.get('uom','')}")

#         c.setFont("Times-Roman", 6)
#         c.drawString(text_area_width * 0.85, row2_y, f"Serial: {item.get('unique_serial_no','')}")

#     else:
#         # Single row: common fields only
#         text_y = footer_y + footer_height * 0.45

#         c.setFillColorRGB(0, 0, 0)
#         c.setFont("Times-Bold", 7)
#         c.drawString(8, text_y, f"Customer: {customer_name}")
#         c.drawString(text_area_width * 0.35, text_y, f"PO No: {customer_po_no}")
#         c.drawString(text_area_width * 0.62, text_y, f"Invoice: {invoice_no}")

#         c.setFont("Times-Roman", 6)
#         c.drawString(text_area_width * 0.85, text_y, "QC Verified — Wootz Metal Solutions")


# ............
def _draw_logo(c, footer_height):
    """Bottom-left logo only."""
    logo_h = footer_height * 0.30
    logo_w = logo_h * 2.5  # adjust once you see actual logo aspect ratio
    try:
        c.drawImage(LOGO_PATH, 8, 4, width=logo_w, height=logo_h,
                    preserveAspectRatio=True, mask='auto')
    except Exception:
        pass


def _draw_stamp_and_signoff(c, by_name, attested_date_str, x, footer_height):
    """Stamp on top, By/Date text below it — placed just left of the QR."""
    stamp_size = footer_height * 0.80
    stamp_y = footer_height - stamp_size - 4

    try:
        c.drawImage(STAMP_PATH, x, stamp_y, width=stamp_size, height=stamp_size,
                    preserveAspectRatio=True, mask='auto')
    except Exception:
        pass

    # Fixed positions, independent of stamp size
    text_y_by = footer_height * 0.18
    text_y_date = footer_height * 0.08

    c.setFont("Times-Roman", 6)
    c.drawString(x, text_y_by, f"By: {by_name or ''}")
    c.drawString(x, text_y_date, f"Date: {attested_date_str or ''}")

def create_footer_pdf(
    customer_name: str,
    customer_po_no: str,
    customer_po_date: str,
    invoice_no: str,
    invoice_date: str,
    verify_url: str,
    page_width: float,
    page_height: float,
    by_name: str,
    attested_date_str: str,
    item: Dict = None
) -> bytes:
    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=(page_width, page_height))

    # footer_height = min(page_height * (0.095 if item else 0.09), 75 if item else 78)
    footer_height = min(page_height * (0.095 if item else 0.085), 72 if item else 70)
    footer_y = 0

    # c.setFillColorRGB(0.95, 0.95, 0.95)
    c.setFillColorRGB(1, 1, 1)
    # c.setStrokeColorRGB(0.7, 0.7, 0.7)
    c.setStrokeColorRGB(1, 1, 1)
    c.rect(0, footer_y, page_width, footer_height, fill=1, stroke=1)

    qr_size = footer_height * 0.85
    stamp_block_width = 70
    text_x_start = 8
    text_area_width = page_width - qr_size - stamp_block_width - 30

    c.setFillColorRGB(0, 0, 0)

    if item:
        row1_y = footer_y + footer_height * 0.80
        row2_y = footer_y + footer_height * 0.58
        row3_y = footer_y + footer_height * 0.36
        # row4_y = footer_y + footer_height * 0.34

        # Row 1 — Customer / PO / Invoice / Customer PO Line
        _draw_label_value(c, text_x_start, row1_y, "Customer: ", customer_name, size=7)
        _draw_label_value(c, text_x_start + text_area_width * 0.25, row1_y, "PO No: ", f"{customer_po_no} , {customer_po_date}", size=7)
        _draw_label_value(c, text_x_start + text_area_width * 0.50, row1_y, "Invoice: ", f"{invoice_no} , {invoice_date}", size=7)
        _draw_label_value(c, text_x_start + text_area_width * 0.75, row1_y, "Customer PO Line: ", item.get('po_line_no',''), size=7)

        # Row 2 — Customer Part No / Heat-Lot / Qty / Wootz SKU
        _draw_label_value(c, text_x_start, row2_y, "Customer Part No: ", item.get('customer_part_no',''), size=7)
        _draw_label_value(c, text_x_start + text_area_width * 0.25, row2_y, "Heat/Lot: ", f"{item.get('heat_no','')} / {item.get('lot_no','')}", size=7)
        _draw_label_value(c, text_x_start + text_area_width * 0.50, row2_y, "Qty: ", f"{item.get('qty_supplied','')} {item.get('uom','')}", size=7)
        # _draw_label_value(c, text_x_start + text_area_width * 0.75, row2_y, "Wootz SKU: ", item.get('wootz_sku',''), size=7)

        # Row 3 — Customer Item Desc (full width)
        cust_desc = (item.get('customer_item_desc') or '')[:80]
        _draw_label_value(c, text_x_start, row3_y, "Customer Item Description: ", cust_desc, size=7)

        # Row 4 — Wootz Item Description (full width)
        # wootz_desc = (item.get('wootz_item_desc') or '')[:80]
        # _draw_label_value(c, text_x_start, row4_y, "Wootz Item Description: ", wootz_desc, size=7)

    else:
        text_y = footer_y + footer_height * 0.55
        _draw_label_value(c, text_x_start, text_y, "Customer: ", customer_name, size=8)
        _draw_label_value(c, text_x_start + text_area_width * 0.35, text_y, "PO No: ", f"{customer_po_no} , {customer_po_date}", size=7.5)
        _draw_label_value(c, text_x_start + text_area_width * 0.65, text_y, "Invoice: ", f"{invoice_no} , {invoice_date}", size=7.5)

    _draw_logo(c, footer_height)

    stamp_x = page_width - qr_size - stamp_block_width - 16
    _draw_stamp_and_signoff(c, by_name, attested_date_str, stamp_x, footer_height)

    _draw_qrcode(
        c, verify_url,
        page_width - qr_size - 8,
        footer_y + (footer_height - qr_size) / 2,
        qr_size
    )

    c.save()
    packet.seek(0)
    return packet.read()
# ...............

# def create_footer_pdf(
#     customer_name: str,
#     customer_po_no: str,
#     invoice_no: str,
#     verify_url: str,
#     page_width: float,
#     page_height: float,
#     item: Dict = None
# ) -> bytes:
#     packet = io.BytesIO()
#     c = canvas.Canvas(packet, pagesize=(page_width, page_height))

#     # Same height regardless of item or not — QR stays the same size either way
#     footer_height = min(page_height * 0.075, 68)
#     footer_y = 0

#     c.setFillColorRGB(0.95, 0.95, 0.95)
#     c.setStrokeColorRGB(0.7, 0.7, 0.7)
#     c.rect(0, footer_y, page_width, footer_height, fill=1, stroke=1)

#     qr_size = footer_height * 0.85
#     text_area_width = page_width - qr_size - 20

#     c.setFillColorRGB(0, 0, 0)

#     if item:
#         row1_y = footer_y + footer_height * 0.68
#         row2_y = footer_y + footer_height * 0.32

#         _draw_label_value(c, 8, row1_y, "Customer: ", customer_name, size=8)
#         _draw_label_value(c, text_area_width * 0.35, row1_y, "PO No: ", customer_po_no, size=8)
#         _draw_label_value(c, text_area_width * 0.62, row1_y, "Invoice: ", invoice_no, size=8)

#         sku = item.get("wootz_sku") or ""
#         desc = (item.get("wootz_item_desc") or "")[:25]
#         _draw_label_value(c, 8, row2_y, "SKU: ", f"{sku} — {desc}", size=8)
#         _draw_label_value(c, text_area_width * 0.35, row2_y, "Heat/Lot: ", f"{item.get('heat_no','')} / {item.get('lot_no','')}", size=8)
#         _draw_label_value(c, text_area_width * 0.62, row2_y, "Qty: ", f"{item.get('qty_supplied','')} {item.get('uom','')}", size=8)

#         c.setFont("Times-Roman", 7)
#         c.drawString(text_area_width * 0.85, row1_y, "QC Verified")

#     else:
#         text_y = footer_y + footer_height * 0.45

#         _draw_label_value(c, 8, text_y, "Customer: ", customer_name, size=8)
#         _draw_label_value(c, text_area_width * 0.35, text_y, "PO No: ", customer_po_no, size=8)
#         _draw_label_value(c, text_area_width * 0.62, text_y, "Invoice: ", invoice_no, size=8)

#         c.setFont("Times-Roman", 7)
#         c.drawString(text_area_width * 0.85, text_y, "QC Verified")

#     _draw_qrcode(
#         c, verify_url,
#         page_width - qr_size - 8,
#         footer_y + (footer_height - qr_size) / 2,
#         qr_size
#     )

#     c.save()
#     packet.seek(0)
#     return packet.read()



# --------------------------------------------------
# Landscape summary sheet — becomes page 1 of the attested PDF
# --------------------------------------------------
# def create_summary_sheet(
#     invoice_no: str,
#     customer_name: str,
#     customer_po_no: str,
#     items: List[Dict]
# ) -> bytes:
#     packet = io.BytesIO()
#     page_size = landscape(A4)
#     page_width, page_height = page_size
#     c = canvas.Canvas(packet, pagesize=page_size)

#     def draw_header():
#         c.setFont("Times-Bold", 14)
#         c.drawString(30, page_height - 40, "Wootz Metal Solutions India Pvt Ltd — Material Traceability Summary")
#         c.setFont("Times-Roman", 10)
#         c.drawString(30, page_height - 60, f"Customer: {customer_name}    PO No: {customer_po_no}    Invoice No: {invoice_no}")
#         c.line(30, page_height - 70, page_width - 30, page_height - 70)

#     draw_header()
#     row_y = page_height - 95
#     row_height = 34  # each item takes 2 lines, so a bit more vertical space per item

#     for item in items:
#         if row_y < 60:
#             c.showPage()
#             draw_header()
#             row_y = page_height - 95

#         c.setFont("Times-Bold", 8)
#         c.drawString(30, row_y, f"SKU: {item.get('wootz_sku','')}")
#         c.drawString(150, row_y, f"Wootz Desc: {(item.get('wootz_item_desc') or '')[:35]}")
#         c.drawString(420, row_y, f"Serial No: {item.get('unique_serial_no','')}")
#         c.drawString(600, row_y, f"Page No: {item.get('page_start','')}-{item.get('page_end','')}")

#         c.setFont("Times-Roman", 7.5)
#         line2_y = row_y - 14
#         c.drawString(30, line2_y, f"PO Line: {item.get('po_line_no','')}")
#         c.drawString(150, line2_y, f"Cust Part No: {item.get('customer_part_no','')}")
#         c.drawString(280, line2_y, f"Cust Item Desc: {(item.get('customer_item_desc') or '')[:30]}")
#         c.drawString(500, line2_y, f"Heat/Lot: {item.get('heat_no','')}/{item.get('lot_no','')}")
#         c.drawString(620, line2_y, f"Qty: {item.get('qty_supplied','')} {item.get('uom','')}")

#         c.line(30, row_y - row_height + 18, page_width - 30, row_y - row_height + 18)
#         row_y -= row_height

#     c.save()
#     packet.seek(0)
#     return packet.read()

# ...................
def create_summary_sheet(
    invoice_no: str,
    invoice_date: str,
    customer_name: str,
    customer_po_no: str,
    customer_po_date: str,
    items: List[Dict]
) -> bytes:
    packet = io.BytesIO()
    page_size = landscape(A4)
    page_width, page_height = page_size
    c = canvas.Canvas(packet, pagesize=page_size)

    # Fixed column x-positions, used consistently for both header and rows
    COL = [30, 170, 440, 640]
    logo_h = 50

    def draw_header():
        # Logo — top left
         # Logo — bigger, top left
        logo_h = 50
        logo_w = logo_h * 2.2  # adjust multiplier to match your logo's aspect ratio
        try:
            c.drawImage(LOGO_PATH, 30, page_height - logo_h - 10, width=logo_w, height=logo_h,
                        preserveAspectRatio=True, mask='auto')
        except Exception:
            pass

        # Title — below the logo
        c.setFont("Times-Bold", 15)
        c.drawString(30, page_height - logo_h - 30, "Wootz Metal Solutions India Pvt Ltd — Summary of Test Certificates")

        _draw_label_value(c, 30, page_height - logo_h - 48, "Customer: ", customer_name, size=10)
        _draw_label_value(c, 30, page_height - logo_h - 63, "PO No: ", f"{customer_po_no} , {customer_po_date}", size=10)
        _draw_label_value(c, 30, page_height - logo_h - 78, "Invoice No: ", f"{invoice_no} , {invoice_date}", size=10)

        c.line(30, page_height - logo_h - 88, page_width - 30, page_height - logo_h - 88)

    draw_header()
    row_y = page_height - logo_h - 122
    row_height = 50

    for item in items:
        if row_y < 60:
            c.showPage()
            draw_header()
            row_y = page_height - logo_h - 112

        _draw_label_value(c, COL[0], row_y, "SKU: ", item.get('wootz_sku',''), size=9)
        _draw_label_value(c, COL[1], row_y, "Wootz Desc: ", (item.get('wootz_item_desc') or '')[:50], size=9)
        # _draw_label_value(c, COL[2], row_y, "Serial No: ", item.get('unique_serial_no',''), size=9)
        page_start = item.get('page_start')
        page_end = item.get('page_end')
        if page_start and page_end:
            _draw_label_value(c, COL[3], row_y, "Page No: ", f"{page_start}-{page_end}", size=9)

        line2_y = row_y - 16
        _draw_label_value(c, COL[0], line2_y, "PO Line: ", item.get('po_line_no',''), size=8.5)
        _draw_label_value(c, COL[1], line2_y, "Cust Part No: ", item.get('customer_part_no',''), size=8.5)
        _draw_label_value(c, COL[2], line2_y, "Heat/Lot: ", f"{item.get('heat_no','')} / {item.get('lot_no','')}", size=8.5)
        _draw_label_value(c, COL[3], line2_y, "Qty: ", f"{item.get('qty_supplied','')} {item.get('uom','')}", size=8.5)

        # Cust item desc on its own line since it can be long
        line3_y = row_y - 32
        _draw_label_value(c, COL[0], line3_y, "Customer Item Description: ", (item.get('customer_item_desc') or '')[:60], size=8.5)

        c.line(30, row_y - row_height + 14, page_width - 30, row_y - row_height + 14)  # was +20, now +14 
        row_y -= row_height

    c.save()
    packet.seek(0)
    return packet.read()
# ................

# --------------------------------------------------
# Main entry point — called by attest.py
# Fully in-memory: bytes in, bytes out. No disk access.
# --------------------------------------------------
# def stamp_pdf(
#     input_bytes: bytes,
#     invoice_no: str,
#     customer_name: str,
#     customer_po_no: str,
#     items: List[Dict],
#     attestation_mode: str,
#     verify_url: str
# ) -> bytes:
#     reader = PdfReader(io.BytesIO(input_bytes))
#     writer = PdfWriter()

#     # 1. Summary sheet goes first
#     summary_bytes = create_summary_sheet(invoice_no, customer_name, customer_po_no, items)
#     summary_reader = PdfReader(io.BytesIO(summary_bytes))
#     for p in summary_reader.pages:
#         writer.add_page(p)

#     # 2. Stamp every original page with the common footer.
#     #    In item_specific mode, also add the item strip if the page falls in that item's range.
#     for page_index, page in enumerate(reader.pages, start=1):
#         page_width = float(page.mediabox.width)
#         page_height = float(page.mediabox.height)

#         blank = PageObject.create_blank_page(width=page_width, height=page_height)

#         transform = Transformation().scale(0.92, 0.88).translate(
#             tx=page_width * 0.04,
#             ty=page_height * 0.10
#         )
#         blank.merge_transformed_page(page, transform)

#         footer_height = min(page_height * 0.08, 70)

#         footer_bytes = create_common_footer_pdf(
#             customer_name=customer_name,
#             customer_po_no=customer_po_no,
#             invoice_no=invoice_no,
#             verify_url=verify_url,
#             page_width=page_width,
#             page_height=page_height
#         )
#         footer_reader = PdfReader(io.BytesIO(footer_bytes))
#         blank.merge_page(footer_reader.pages[0])

#         if attestation_mode == "item_specific":
#             matching_item = next(
#                 (
#                     i for i in items
#                     if i.get("page_start") and i.get("page_end")
#                     and i["page_start"] <= page_index <= i["page_end"]
#                 ),
#                 None
#             )
#             if matching_item:
#                 stamp_bytes = create_item_stamp_pdf(matching_item, page_width, page_height, footer_height)
#                 stamp_reader = PdfReader(io.BytesIO(stamp_bytes))
#                 blank.merge_page(stamp_reader.pages[0])

#         writer.add_page(blank)

#     output_buffer = io.BytesIO()
#     writer.write(output_buffer)
#     output_buffer.seek(0)
#     return output_buffer.read()

# def stamp_pdf(
#     input_bytes: bytes,
#     invoice_no: str,
#     customer_name: str,
#     customer_po_no: str,
#     items: List[Dict],
#     attestation_mode: str,
#     verify_url: str
# ) -> bytes:
#     reader = PdfReader(io.BytesIO(input_bytes))
#     writer = PdfWriter()

#     summary_bytes = create_summary_sheet(invoice_no, customer_name, customer_po_no, items)
#     summary_reader = PdfReader(io.BytesIO(summary_bytes))
#     for p in summary_reader.pages:
#         writer.add_page(p)

#     for page_index, page in enumerate(reader.pages, start=1):
#         page_width = float(page.mediabox.width)
#         page_height = float(page.mediabox.height)

#         blank = PageObject.create_blank_page(width=page_width, height=page_height)

#         transform = Transformation().scale(0.92, 0.88).translate(
#             tx=page_width * 0.04,
#             ty=page_height * 0.10
#         )
#         blank.merge_transformed_page(page, transform)

#         matching_item = None
#         if attestation_mode == "item_specific":
#             matching_item = next(
#                 (
#                     i for i in items
#                     if i.get("page_start") and i.get("page_end")
#                     and i["page_start"] <= page_index <= i["page_end"]
#                 ),
#                 None
#             )

#         footer_bytes = create_footer_pdf(
#             customer_name=customer_name,
#             customer_po_no=customer_po_no,
#             invoice_no=invoice_no,
#             verify_url=verify_url,
#             page_width=page_width,
#             page_height=page_height,
#             item=matching_item
#         )
#         footer_reader = PdfReader(io.BytesIO(footer_bytes))
#         blank.merge_page(footer_reader.pages[0])

#         writer.add_page(blank)

#     output_buffer = io.BytesIO()
#     writer.write(output_buffer)
#     output_buffer.seek(0)
#     return output_buffer.read()

# .....................
def stamp_pdf(
    input_bytes: bytes,
    invoice_no: str,
    invoice_date: str,
    customer_name: str,
    customer_po_no: str,
    customer_po_date: str,
    items: List[Dict],
    attestation_mode: str,
    verify_url: str,
    by_name: str,
    attested_date_str: str
) -> bytes:
    reader = PdfReader(io.BytesIO(input_bytes))
    writer = PdfWriter()

    summary_bytes = create_summary_sheet(
        invoice_no=invoice_no,
        invoice_date=invoice_date,
        customer_name=customer_name,
        customer_po_no=customer_po_no,
        customer_po_date=customer_po_date,
        items=items
    )
    summary_reader = PdfReader(io.BytesIO(summary_bytes))
    for p in summary_reader.pages:
        writer.add_page(p)

    for page_index, page in enumerate(reader.pages, start=1):
        page_width = float(page.mediabox.width)
        page_height = float(page.mediabox.height)

        blank = PageObject.create_blank_page(width=page_width, height=page_height)

        transform = Transformation().scale(0.92, 0.88).translate(
            tx=page_width * 0.04,
            ty=page_height * 0.10
        )
        blank.merge_transformed_page(page, transform)

        matching_item = None
        if attestation_mode == "item_specific":
            matching_item = next(
                (
                    i for i in items
                    if i.get("page_start") and i.get("page_end")
                    and i["page_start"] <= page_index <= i["page_end"]
                ),
                None
            )

        footer_bytes = create_footer_pdf(
            customer_name=customer_name,
            customer_po_no=customer_po_no,
            customer_po_date=customer_po_date,
            invoice_no=invoice_no,
            invoice_date=invoice_date,
            verify_url=verify_url,
            page_width=page_width,
            page_height=page_height,
            by_name=by_name,
            attested_date_str=attested_date_str,
            item=matching_item
        )
        footer_reader = PdfReader(io.BytesIO(footer_bytes))
        blank.merge_page(footer_reader.pages[0])

        writer.add_page(blank)

    output_buffer = io.BytesIO()
    writer.write(output_buffer)
    output_buffer.seek(0)
    return output_buffer.read()
# ....................

