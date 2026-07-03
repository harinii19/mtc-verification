# from fastapi import APIRouter, Depends, HTTPException
# from fastapi.responses import FileResponse
# from sqlalchemy.orm import Session
# from app.database import get_db
# from app.models import MTC, Order, OrderItem, AttestedCertificate, AdminUser
# from app.routers.mtc import get_current_admin
# from app.utils.pdf_stamper import stamp_pdf
# import uuid, os

# router = APIRouter(prefix="/attest", tags=["attest"])

# BASE_VERIFY_URL = "http://localhost:8000/verify"
# ATTESTED_DIR = "storage/attested"


# # --------------------------------------------------
# # Attest an MTC
# # --------------------------------------------------
# @router.post("/{mtc_id}")
# def attest_mtc(
#     mtc_id: int,
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     # Fetch MTC
#     mtc = db.query(MTC).filter(MTC.id == mtc_id).first()
#     if not mtc:
#         raise HTTPException(status_code=404, detail="MTC not found")

#     if mtc.status != "pending":
#         raise HTTPException(status_code=400, detail="MTC is already attested or rejected")

#     if not mtc.order_item_id:
#         raise HTTPException(status_code=400, detail="MTC is not linked to an order item yet")

#     # Fetch order item and order
#     order_item = db.query(OrderItem).filter(
#         OrderItem.id == mtc.order_item_id
#     ).first()

#     order = db.query(Order).filter(
#         Order.id == order_item.order_id
#     ).first()

#     # Generate verification UUID and URL
#     verification_uuid = uuid.uuid4()
#     verify_url = f"{BASE_VERIFY_URL}/{verification_uuid}"

#     # Output path for attested PDF
#     os.makedirs(ATTESTED_DIR, exist_ok=True)
#     attested_filename = f"attested_{verification_uuid}.pdf"
#     attested_file_path = os.path.join(ATTESTED_DIR, attested_filename)

#     # Stamp the PDF
#     stamp_pdf(
#         input_path=mtc.original_file_key,
#         output_path=attested_file_path,
#         po_number=order.po_number or "",
#         heat_number=order_item.heat_number or "",
#         invoice_number=order.invoice_number or "",
#         description=order_item.description or "",
#         quantity=str(order_item.quantity or ""),
#         verify_url=verify_url
#     )

#     # Save attested certificate to DB
#     cert = AttestedCertificate(
#         verification_uuid=verification_uuid,
#         mtc_id=mtc.id,
#         attested_file_key=attested_file_path,
#         storage_provider="local",
#         attested_by=current_admin.id
#     )
#     db.add(cert)

#     # Update MTC status
#     mtc.status = "attested"
#     db.commit()
#     db.refresh(cert)

#     return {
#         "message": "MTC attested successfully",
#         "verification_uuid": str(verification_uuid),
#         "verify_url": verify_url,
#         "attested_file": attested_file_path
#     }



# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session
# from app.database import get_db
# from app.models import MTC, Order, OrderItem, AttestedCertificate, AdminUser
# from app.routers.mtc import get_current_admin
# from app.utils.pdf_stamper import stamp_pdf
# import uuid
# import os
# import secrets

# router = APIRouter(prefix="/attest", tags=["attest"])

# BASE_VERIFY_URL = "http://localhost:8000/verify"
# ATTESTED_DIR = "storage/attested"


# # --------------------------------------------------
# # Attest an MTC
# # --------------------------------------------------
# @router.post("/{mtc_id}")
# def attest_mtc(
#     mtc_id: int,
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     # Fetch MTC
#     mtc = db.query(MTC).filter(MTC.id == mtc_id).first()
#     if not mtc:
#         raise HTTPException(status_code=404, detail="MTC not found")

#     if mtc.status != "pending":
#         raise HTTPException(status_code=400, detail="MTC is already attested or rejected")

#     if not mtc.order_item_id:
#         raise HTTPException(status_code=400, detail="MTC is not linked to an order item yet")

#     # Fetch order item and order
#     order_item = db.query(OrderItem).filter(
#         OrderItem.id == mtc.order_item_id
#     ).first()

#     order = db.query(Order).filter(
#         Order.id == order_item.order_id
#     ).first()

#     # creation of UUID for verify URL that goes into data matrix
#     verification_uuid = uuid.uuid4()
#     verify_url = f"{BASE_VERIFY_URL}/{verification_uuid}"

#     # Separate secret token for filename — never exposed
#     file_secret = secrets.token_hex(16)
#     original_name = os.path.splitext(mtc.original_filename)[0]
#     attested_filename = f"{mtc.id}_{original_name}_{file_secret}.pdf"

#     os.makedirs(ATTESTED_DIR, exist_ok=True)
#     attested_file_path = os.path.join(ATTESTED_DIR, attested_filename)

#     # Stamp the PDF
#     stamp_pdf(
#         input_path=mtc.original_file_key,
#         output_path=attested_file_path,
#         po_number=order.po_number or "",
#         heat_number=order_item.heat_number or "",
#         invoice_number=order.invoice_number or "",
#         description=order_item.description or "",
#         quantity=str(order_item.quantity or ""),
#         verify_url=verify_url
#     )

#     # Save attested certificate to DB
#     cert = AttestedCertificate(
#         verification_uuid=verification_uuid,
#         mtc_id=mtc.id,
#         attested_file_key=attested_file_path,
#         storage_provider="local",
#         attested_by=current_admin.id
#     )
#     db.add(cert)

#     # Update MTC status
#     mtc.status = "attested"
#     db.commit()
#     db.refresh(cert)

#     return {
#         "message": "MTC attested successfully",
#         "verification_uuid": str(verification_uuid),
#         "verify_url": verify_url
#     }


# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session
# from pydantic import BaseModel
# from typing import Optional
# from app.database import get_db
# from app.models import MTC, Order, OrderItem, AttestedCertificate, AdminUser
# from app.routers.mtc import get_current_admin
# from app.utils.pdf_stamper import stamp_pdf
# import uuid
# import os
# import secrets

# router = APIRouter(prefix="/attest", tags=["attest"])

# BASE_VERIFY_URL = os.getenv("BASE_VERIFY_URL", "http://localhost:8000/verify")
# ATTESTED_DIR = "storage/attested"


# # --------------------------------------------------
# # Request Body Schema
# # --------------------------------------------------
# class AttestRequest(BaseModel):
#     order_number: str
#     po_number: str
#     invoice_number: Optional[str] = None
#     description: str
#     quantity: float
#     heat_number: Optional[str] = None


# # --------------------------------------------------
# # Attest MTC
# # --------------------------------------------------
# @router.post("/{mtc_id}")
# def attest_mtc(
#     mtc_id: int,
#     payload: AttestRequest,
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     # Fetch MTC
#     mtc = db.query(MTC).filter(MTC.id == mtc_id).first()
#     if not mtc:
#         raise HTTPException(status_code=404, detail="MTC not found")

#     if mtc.status != "pending":
#         raise HTTPException(status_code=400, detail="MTC is already attested or rejected")

#     # Create order
#     order = Order(
#         order_number=payload.order_number,
#         po_number=payload.po_number,
#         invoice_number=payload.invoice_number
#     )
#     db.add(order)
#     db.flush()

#     # Create order item
#     order_item = OrderItem(
#         order_id=order.id,
#         description=payload.description,
#         quantity=payload.quantity,
#         heat_number=payload.heat_number
#     )
#     db.add(order_item)
#     db.flush()

#     # Link MTC to order item
#     mtc.order_item_id = order_item.id

#     # Generate verification UUID and verify URL
#     verification_uuid = uuid.uuid4()
#     verify_url = f"{BASE_VERIFY_URL}/{verification_uuid}"

#     # Build attested filename
#     file_secret = secrets.token_hex(16)
#     original_name = os.path.splitext(mtc.original_filename)[0]
#     attested_filename = f"{mtc.id}_{original_name}_{file_secret}.pdf"

#     os.makedirs(ATTESTED_DIR, exist_ok=True)
#     attested_file_path = os.path.join(ATTESTED_DIR, attested_filename)

#     # Stamp the PDF
#     stamp_pdf(
#         input_path=mtc.original_file_key,
#         output_path=attested_file_path,
#         po_number=payload.po_number or "",
#         heat_number=payload.heat_number or "",
#         invoice_number=payload.invoice_number or "",
#         description=payload.description or "",
#         quantity=str(payload.quantity or ""),
#         verify_url=verify_url
#     )

#     # Save attested certificate to DB
#     cert = AttestedCertificate(
#         verification_uuid=verification_uuid,
#         mtc_id=mtc.id,
#         attested_file_key=attested_file_path,
#         storage_provider="local",
#         attested_by=current_admin.id
#     )
#     db.add(cert)

#     # Update MTC status
#     mtc.status = "attested"
#     db.commit()
#     db.refresh(cert)

#     return {
#         "message": "MTC attested successfully",
#         "verification_uuid": str(verification_uuid),
#         "verify_url": verify_url
#     }


# attest.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.database import get_db
from app.models import MTC, Item, AdminUser, MTCStatus
from app.core.auth import get_current_admin
from app.routers.mtc import ItemInput
from app.utils.sharepoint import download_file, upload_to_attested, SharePointFileNotFound
from app.utils.pdf_stamper import stamp_pdf
import uuid
import os
import secrets
import re

def sanitize_filename_component(name: str) -> str:
    """Strip characters that break SharePoint/Graph URL paths."""
    name = name.strip()
    name = re.sub(r'[<>:"/\\|?*#%&+]', '_', name)
    name = re.sub(r'\s+', '_', name)
    return name

router = APIRouter(prefix="/attest", tags=["attest"])

BASE_VERIFY_URL = os.getenv("BASE_VERIFY_URL", "http://localhost:8000/verify")


# --------------------------------------------------
# Request Body Schema
# --------------------------------------------------
class AttestRequest(BaseModel):
    attestation_mode: str  # "item_specific" | "common_footer_only"
    items: List[ItemInput]
    by_name: str


# --------------------------------------------------
# Generate & Attest MTC
# --------------------------------------------------
@router.post("/{mtc_id}")
async def attest_mtc(
    mtc_id: int,
    payload: AttestRequest,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    if payload.attestation_mode not in ("item_specific", "common_footer_only"):
        raise HTTPException(status_code=400, detail="Invalid attestation_mode")

    if len(payload.items) == 0:
        raise HTTPException(status_code=400, detail="At least one item is required to attest")

    mtc = db.query(MTC).filter(MTC.id == mtc_id).first()
    if not mtc:
        raise HTTPException(status_code=404, detail="MTC not found")

    if mtc.status != MTCStatus.pending:
        raise HTTPException(status_code=400, detail="MTC is already attested")

    invoice = mtc.invoice  # already linked, gives invoice_no / customer_name / customer_po_no

    # Final save of items (whatever's in the form at the moment "Generate & attest" is clicked,
    # whether or not "Save items" was clicked first)
    db.query(Item).filter(Item.mtc_id == mtc_id).delete()
    item_rows = []
    for item_data in payload.items:
        item = Item(
            invoice_id=mtc.invoice_id,
            mtc_id=mtc.id,
            **item_data.dict()
        )
        db.add(item)
        item_rows.append(item)
    db.flush()  # so item_rows have IDs if needed downstream

    # Generate verification UUID and verify URL
    verification_uuid = uuid.uuid4()
    verify_url = f"{BASE_VERIFY_URL}/{verification_uuid}"

    # Build attested filename
    file_secret = secrets.token_hex(16)
    base_filename, _ = os.path.splitext(mtc.original_filename or "file")
    base_filename = sanitize_filename_component(base_filename)
    attested_filename = f"INV{mtc.invoice_id}_MTC{mtc.id}_{base_filename}_{file_secret}.pdf"

    # Download the original from SharePoint (bytes only, never touches disk)
    try:
        original_bytes = await download_file(mtc.original_file_key)
    except SharePointFileNotFound:
        raise HTTPException(
            status_code=410,
            detail="The original MTC file is missing from SharePoint. Cannot attest — please re-upload."
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Could not fetch original MTC from SharePoint: {e}")

    # Build the item list the stamper needs: dicts with page ranges + display fields
    stamp_items = [
        {
            "wootz_sku": i.wootz_sku,
            "wootz_item_desc": i.wootz_item_desc,
            "po_line_no": i.po_line_no,
            "customer_part_no": i.customer_part_no,
            "customer_item_desc": i.customer_item_desc,
            "heat_no": i.heat_no,
            "lot_no": i.lot_no,
            "qty_supplied": i.qty_supplied,
            "unique_serial_no": i.unique_serial_no,
            "uom": i.uom,
            "page_start": i.page_start,
            "page_end": i.page_end,
        }
        for i in item_rows
    ]

    from datetime import datetime
    attested_date_str = datetime.utcnow().strftime("%d-%m-%Y")
    # Stamp fully in memory - bytes in, bytes out, no temp files anywhere
    try:
        attested_bytes = stamp_pdf(
            input_bytes=original_bytes,
            invoice_no=invoice.invoice_no or "",
            invoice_date=invoice.invoice_date.strftime("%d-%m-%Y") if invoice.invoice_date else "",
            customer_name=invoice.customer_name or "",
            customer_po_no=invoice.customer_po_no or "",
            customer_po_date=invoice.customer_po_date.strftime("%d-%m-%Y") if invoice.customer_po_date else "",
            items=stamp_items,
            attestation_mode=payload.attestation_mode,
            verify_url=verify_url,
            by_name=payload.by_name,
            attested_date_str=attested_date_str
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Failed to stamp PDF: {e}")

    # Upload the attested PDF to SharePoint
    try:
        item_id = await upload_to_attested(attested_filename, attested_bytes)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"SharePoint upload failed: {e}")

    # Update MTC row directly — no separate AttestedCertificate table anymore
    mtc.attested_file_key = item_id
    mtc.verification_uuid = verification_uuid
    mtc.status = MTCStatus.attested
    mtc.attested_by = current_admin.id
    from sqlalchemy.sql import func
    mtc.attested_at = func.now()

    db.commit()

    return {
        "message": "MTC attested successfully",
        "mtc_id": mtc.id,
        "verification_uuid": str(verification_uuid),
        "verify_url": verify_url
    }




# FINAL CODE
# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session
# from pydantic import BaseModel
# from typing import Optional
# from app.database import get_db
# from app.models import MTC, Order, OrderItem, AttestedCertificate, AdminUser
# from app.routers.mtc import get_current_admin
# from app.utils.pdf_stamper import stamp_pdf
# import uuid
# import os
# import secrets

# router = APIRouter(prefix="/attest", tags=["attest"])

# BASE_VERIFY_URL = os.getenv("BASE_VERIFY_URL", "http://localhost:8000/verify")
# ATTESTED_DIR = "storage/attested"


# class AttestRequest(BaseModel):
#     order_number: str
#     po_number: str
#     invoice_number: Optional[str] = None
#     description: str
#     quantity: float
#     heat_number: Optional[str] = None


# @router.post("/{mtc_id}")
# def attest_mtc(
#     mtc_id: int,
#     payload: AttestRequest,
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     # Fetch MTC
#     mtc = db.query(MTC).filter(MTC.id == mtc_id).first()
#     if not mtc:
#         raise HTTPException(status_code=404, detail="MTC not found")

#     if mtc.status == "closed":
#         raise HTTPException(status_code=400, detail="MTC is closed")

#     # Create order
#     order = Order(
#         order_number=payload.order_number,
#         po_number=payload.po_number,
#         invoice_number=payload.invoice_number
#     )
#     db.add(order)
#     db.flush()

#     # Create order item
#     order_item = OrderItem(
#         order_id=order.id,
#         description=payload.description,
#         quantity=payload.quantity,
#         heat_number=payload.heat_number
#     )
#     db.add(order_item)
#     db.flush()

#     # Link MTC to order item
#     mtc.order_item_id = order_item.id

#     # Generate verification UUID and verify URL
#     verification_uuid = uuid.uuid4()
#     verify_url = f"{BASE_VERIFY_URL}/{verification_uuid}"

#     #  Build attested filename
#     file_secret = secrets.token_hex(16)
#     original_name = os.path.splitext(mtc.original_filename)[0]
#     attested_filename = f"{mtc.id}_{original_name}_{file_secret}.pdf"

#     os.makedirs(ATTESTED_DIR, exist_ok=True)
#     attested_file_path = os.path.join(ATTESTED_DIR, attested_filename)

#     # Stamp the PDF
#     stamp_pdf(
#         input_path=mtc.original_file_key,
#         output_path=attested_file_path,
#         po_number=payload.po_number or "",
#         heat_number=payload.heat_number or "",
#         invoice_number=payload.invoice_number or "",
#         description=payload.description or "",
#         quantity=str(payload.quantity or ""),
#         verify_url=verify_url
#     )

#     # Save attested certificate to DB
#     cert = AttestedCertificate(
#         verification_uuid=verification_uuid,
#         mtc_id=mtc.id,
#         attested_file_key=attested_file_path,
#         storage_provider="local",
#         attested_by=current_admin.id
#     )
#     db.add(cert)

#     # MTC status stays "pending" — NO status change
#     db.commit()
#     db.refresh(cert)

#     return {
#         "message": "MTC attested successfully",
#         "verification_uuid": str(verification_uuid),
#         "verify_url": verify_url
#     }