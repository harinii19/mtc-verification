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

# attest.py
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
from typing import Optional
from app.database import get_db
from app.models import MTC, Order, OrderItem, AttestedCertificate, AdminUser
from app.routers.mtc import get_current_admin
from app.utils.pdf_stamper import stamp_pdf
from app.utils.sharepoint import download_file, upload_to_attested
import uuid
import os
import secrets

router = APIRouter(prefix="/attest", tags=["attest"])

BASE_VERIFY_URL = os.getenv("BASE_VERIFY_URL", "http://localhost:8000/verify")


# --------------------------------------------------
# Request Body Schema
# --------------------------------------------------
class AttestRequest(BaseModel):
    order_number: str
    po_number: str
    invoice_number: Optional[str] = None
    description: str
    quantity: float
    heat_number: Optional[str] = None


# --------------------------------------------------
# Attest MTC
# --------------------------------------------------
@router.post("/{mtc_id}")
async def attest_mtc(
    mtc_id: int,
    payload: AttestRequest,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    # Fetch MTC
    mtc = db.query(MTC).filter(MTC.id == mtc_id).first()
    if not mtc:
        raise HTTPException(status_code=404, detail="MTC not found")

    if mtc.status != "pending":
        raise HTTPException(status_code=400, detail="MTC is already attested or rejected")

    # Create order
    order = Order(
        order_number=payload.order_number,
        po_number=payload.po_number,
        invoice_number=payload.invoice_number
    )
    db.add(order)
    db.flush()

    # Create order item
    order_item = OrderItem(
        order_id=order.id,
        description=payload.description,
        quantity=payload.quantity,
        heat_number=payload.heat_number
    )
    db.add(order_item)
    db.flush()

    # Link MTC to order item
    mtc.order_item_id = order_item.id

    # Generate verification UUID and verify URL
    verification_uuid = uuid.uuid4()
    verify_url = f"{BASE_VERIFY_URL}/{verification_uuid}"

    # Build attested filename
    file_secret = secrets.token_hex(16)
    original_name = os.path.splitext(mtc.original_filename)[0]
    attested_filename = f"{mtc.id}_{original_name}_{file_secret}.pdf"

    # Download the original from SharePoint (bytes only, never touches disk)
    try:
        original_bytes = await download_file(mtc.original_file_key)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Could not fetch original MTC from SharePoint: {e}")

    # Stamp fully in memory - bytes in, bytes out, no temp files anywhere
    try:
        attested_bytes = stamp_pdf(
            input_bytes=original_bytes,
            po_number=payload.po_number or "",
            heat_number=payload.heat_number or "",
            invoice_number=payload.invoice_number or "",
            description=payload.description or "",
            quantity=str(payload.quantity or ""),
            verify_url=verify_url
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=f"Invalid PDF: {e}"
        )

    # Upload the attested PDF to SharePoint
    try:
        item_id = await upload_to_attested(attested_filename, attested_bytes)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"SharePoint upload failed: {e}")

    # Save attested certificate to DB
    cert = AttestedCertificate(
        verification_uuid=verification_uuid,
        mtc_id=mtc.id,
        attested_file_key=item_id,
        storage_provider="sharepoint",
        attested_by=current_admin.id
    )
    db.add(cert)

    # Update MTC status
    mtc.status = "attested"
    db.commit()
    db.refresh(cert)

    return {
        "message": "MTC attested successfully",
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