# from fastapi import (
#     APIRouter,
#     Depends,
#     HTTPException,
#     UploadFile,
#     File
# )
# from fastapi.responses import FileResponse
# from fastapi.security import OAuth2PasswordBearer

# from sqlalchemy.orm import Session

# from jose import jwt, JWTError

# from dotenv import load_dotenv

# from app.database import get_db
# from app.models import MTC, AdminUser

# import os
# import shutil
# import uuid

# load_dotenv()

# router = APIRouter(
#     prefix="/mtc",
#     tags=["mtc"]
# )

# SECRET_KEY = os.getenv("SECRET_KEY")
# ALGORITHM = "HS256"

# PENDING_DIR = "storage/pending"

# oauth2_scheme = OAuth2PasswordBearer(
#     tokenUrl="/auth/login"
# )


# # --------------------------------------------------
# # Get Current Logged-in Admin
# # --------------------------------------------------
# def get_current_admin(
#     token: str = Depends(oauth2_scheme),
#     db: Session = Depends(get_db)
# ):
#     try:
#         payload = jwt.decode(
#             token,
#             SECRET_KEY,
#             algorithms=[ALGORITHM]
#         )

#         admin_id = payload.get("sub")

#         if admin_id is None:
#             raise HTTPException(
#                 status_code=401,
#                 detail="Invalid token"
#             )

#         admin = (
#             db.query(AdminUser)
#             .filter(AdminUser.id == int(admin_id))
#             .first()
#         )

#         if not admin:
#             raise HTTPException(
#                 status_code=401,
#                 detail="Admin not found"
#             )

#         return admin

#     except JWTError:
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid token"
#         )


# # --------------------------------------------------
# # Upload MTC PDF
# # --------------------------------------------------
# @router.post("/upload")
# def upload_mtc(
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     if file.content_type != "application/pdf":
#         raise HTTPException(
#             status_code=400,
#             detail="Only PDF files are allowed"
#         )

#     os.makedirs(PENDING_DIR, exist_ok=True)

#     unique_filename = (
#         f"{uuid.uuid4()}_{file.filename}"
#     )

#     file_path = os.path.join(
#         PENDING_DIR,
#         unique_filename
#     )

#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(
#             file.file,
#             buffer
#         )

#     mtc = MTC(
#         original_file_key=file_path,
#         original_filename=file.filename,
#         storage_provider="local",
#         status="pending",
#         pulled_by=current_admin.id
#     )

#     db.add(mtc)
#     db.commit()
#     db.refresh(mtc)

#     return {
#         "message": "MTC uploaded successfully",
#         "mtc_id": mtc.id,
#         "original_filename": file.filename,
#         "stored_file": unique_filename,
#         "status": mtc.status
#     }


# # --------------------------------------------------
# # List Pending MTCs
# # --------------------------------------------------
# @router.get("/pending")
# def get_pending_mtcs(
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     mtcs = (
#         db.query(MTC)
#         .filter(MTC.status == "pending")
#         .all()
#     )

#     return [
#         {
#             "id": mtc.id,
#             "original_filename": mtc.original_filename,
#             "file": mtc.original_file_key,
#             "status": mtc.status,
#             "pulled_at": mtc.pulled_at
#         }
#         for mtc in mtcs
#     ]


# # --------------------------------------------------
# # Get Single MTC
# # --------------------------------------------------
# @router.get("/{mtc_id}")
# def get_mtc(
#     mtc_id: int,
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     mtc = (
#         db.query(MTC)
#         .filter(MTC.id == mtc_id)
#         .first()
#     )

#     if not mtc:
#         raise HTTPException(
#             status_code=404,
#             detail="MTC not found"
#         )

#     return {
#         "id": mtc.id,
#         "file": mtc.original_file_key,
#         "status": mtc.status,
#         "storage_provider": mtc.storage_provider,
#         "pulled_at": mtc.pulled_at
#     }


# # --------------------------------------------------
# # View PDF
# # --------------------------------------------------
# @router.get("/{mtc_id}/file")
# def view_mtc_pdf(
#     mtc_id: int,
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     mtc = (
#         db.query(MTC)
#         .filter(MTC.id == mtc_id)
#         .first()
#     )

#     if not mtc:
#         raise HTTPException(
#             status_code=404,
#             detail="MTC not found"
#         )

#     if not os.path.exists(mtc.original_file_key):
#         raise HTTPException(
#             status_code=404,
#             detail="PDF file not found"
#         )

#     return FileResponse(
#         mtc.original_file_key,
#         media_type="application/pdf"
#     )

# from fastapi import (
#     APIRouter,
#     Depends,
#     HTTPException,
#     UploadFile,
#     File
# )
# from fastapi.responses import Response
# from fastapi.security import OAuth2PasswordBearer

# from sqlalchemy.orm import Session

# from jose import jwt, JWTError

# from dotenv import load_dotenv

# from app.database import get_db
# from app.models import MTC, AdminUser

# import os
# import shutil

# load_dotenv()

# router = APIRouter(
#     prefix="/mtc",
#     tags=["mtc"]
# )

# SECRET_KEY = os.getenv("SECRET_KEY")
# ALGORITHM = "HS256"

# PENDING_DIR = "storage/pending"

# oauth2_scheme = OAuth2PasswordBearer(
#     tokenUrl="/auth/login"
# )


# # --------------------------------------------------
# # Get Current Logged-in Admin
# # --------------------------------------------------
# def get_current_admin(
#     token: str = Depends(oauth2_scheme),
#     db: Session = Depends(get_db)
# ):
#     try:
#         payload = jwt.decode(
#             token,
#             SECRET_KEY,
#             algorithms=[ALGORITHM]
#         )

#         admin_id = payload.get("sub")

#         if admin_id is None:
#             raise HTTPException(
#                 status_code=401,
#                 detail="Invalid token"
#             )

#         admin = (
#             db.query(AdminUser)
#             .filter(AdminUser.id == int(admin_id))
#             .first()
#         )

#         if not admin:
#             raise HTTPException(
#                 status_code=401,
#                 detail="Admin not found"
#             )

#         return admin

#     except JWTError:
#         raise HTTPException(
#             status_code=401,
#             detail="Invalid token"
#         )


# # --------------------------------------------------
# # Upload MTC PDF
# # --------------------------------------------------
# @router.post("/upload")
# def upload_mtc(
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     if file.content_type != "application/pdf":
#         raise HTTPException(
#             status_code=400,
#             detail="Only PDF files are allowed"
#         )

#     # Create DB row first to get mtc.id
#     mtc = MTC(
#         original_file_key="temp",
#         original_filename=file.filename,
#         storage_provider="local",
#         status="pending",
#         pulled_by=current_admin.id
#     )
#     db.add(mtc)
#     db.commit()
#     db.refresh(mtc)

#     # Use mtc.id as prefix to avoid conflicts
#     os.makedirs(PENDING_DIR, exist_ok=True)
#     pending_filename = f"{mtc.id}_{file.filename}"
#     file_path = os.path.join(PENDING_DIR, pending_filename)

#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     # Update file key now that we have the path
#     mtc.original_file_key = file_path
#     db.commit()

#     return {
#         "message": "MTC uploaded successfully",
#         "mtc_id": mtc.id,
#         "original_filename": file.filename,
#         "status": mtc.status
#     }


# # --------------------------------------------------
# # List Pending MTCs
# # --------------------------------------------------
# @router.get("/pending")
# def get_pending_mtcs(
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     mtcs = (
#         db.query(MTC)
#         .filter(MTC.status == "pending")
#         .all()
#     )

#     return [
#         {
#             "id": mtc.id,
#             "original_filename": mtc.original_filename,
#             "status": mtc.status,
#             "pulled_at": mtc.pulled_at
#         }
#         for mtc in mtcs
#     ]


# # --------------------------------------------------
# # Get Single MTC
# # --------------------------------------------------
# @router.get("/{mtc_id}")
# def get_mtc(
#     mtc_id: int,
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     mtc = (
#         db.query(MTC)
#         .filter(MTC.id == mtc_id)
#         .first()
#     )

#     if not mtc:
#         raise HTTPException(
#             status_code=404,
#             detail="MTC not found"
#         )

#     return {
#         "id": mtc.id,
#         "original_filename": mtc.original_filename,
#         "status": mtc.status,
#         "storage_provider": mtc.storage_provider,
#         "pulled_at": mtc.pulled_at
#     }


# # --------------------------------------------------
# # View PDF (returns bytes, path never exposed)
# # --------------------------------------------------
# @router.get("/{mtc_id}/file")
# def view_mtc_pdf(
#     mtc_id: int,
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     mtc = (
#         db.query(MTC)
#         .filter(MTC.id == mtc_id)
#         .first()
#     )

#     if not mtc:
#         raise HTTPException(
#             status_code=404,
#             detail="MTC not found"
#         )

#     if not os.path.exists(mtc.original_file_key):
#         raise HTTPException(
#             status_code=404,
#             detail="PDF file not found"
#         )

#     with open(mtc.original_file_key, "rb") as f:
#         pdf_bytes = f.read()

#     return Response(
#         content=pdf_bytes,
#         media_type="application/pdf",
#         headers={"Content-Disposition": "inline"}
#     )

# mtc.py
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File
)
from fastapi.responses import Response
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List

from app.database import get_db
from app.models import MTC, Invoice, Item, AdminUser, MTCStatus
from app.utils.sharepoint import upload_to_pending, download_file, SharePointFileNotFound
from app.core.auth import get_current_admin

router = APIRouter(
    prefix="/mtc",
    tags=["mtc"]
)


# --------------------------------------------------
# Schemas
# --------------------------------------------------
class ItemInput(BaseModel):
    wootz_sku: Optional[str] = None
    wootz_item_desc: Optional[str] = None
    po_line_no: Optional[str] = None
    customer_part_no: Optional[str] = None
    customer_item_desc: Optional[str] = None
    heat_no: Optional[str] = None
    lot_no: Optional[str] = None
    qty_supplied: Optional[float] = None
    unique_serial_no: Optional[str] = None
    uom: Optional[str] = None
    page_start: Optional[int] = None
    page_end: Optional[int] = None


class ItemsSaveRequest(BaseModel):
    items: List[ItemInput]


# --------------------------------------------------
# Upload MTC PDF — scoped to an invoice
# invoice_id comes from the URL (page context), not the request body
# --------------------------------------------------
@router.post("/invoice/{invoice_id}")
async def upload_mtc(
    invoice_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    file_bytes = await file.read()
    MAX_SIZE = 20 * 1024 * 1024  # 20MB
    if len(file_bytes) > MAX_SIZE:
        raise HTTPException(status_code=400, detail="File size exceeds the maximum limit of 20MB")

    mtc = MTC(
        invoice_id=invoice_id,
        original_filename=file.filename,
        original_file_key="temp",
        storage_provider="sharepoint",
        status=MTCStatus.pending,
        uploaded_by=current_admin.id
    )
    db.add(mtc)
    db.commit()
    db.refresh(mtc)

    pending_filename = f"{mtc.id}_{file.filename}"

    try:
        item_id = await upload_to_pending(pending_filename, file_bytes)
    except Exception as e:
        db.delete(mtc)
        db.commit()
        raise HTTPException(status_code=502, detail=f"SharePoint upload failed: {e}")

    mtc.original_file_key = item_id
    db.commit()
    db.refresh(mtc)

    return {
        "message": "MTC uploaded successfully",
        "mtc_id": mtc.id,
        "invoice_id": invoice_id,
        "status": mtc.status.value
    }


# --------------------------------------------------
# Get Single MTC (+ invoice context, for the Item Entry header)
# --------------------------------------------------
@router.get("/{mtc_id}")
def get_mtc(
    mtc_id: int,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    mtc = db.query(MTC).filter(MTC.id == mtc_id).first()

    if not mtc:
        raise HTTPException(status_code=404, detail="MTC not found")

    return {
        "id": mtc.id,
        "invoice_id": mtc.invoice_id,
        "status": mtc.status.value,
        "storage_provider": mtc.storage_provider,
        "uploaded_at": mtc.uploaded_at,
        "attested_at": mtc.attested_at,
        "verification_uuid": str(mtc.verification_uuid) if mtc.verification_uuid else None,
        "invoice": {
            "id": mtc.invoice.id,
            "invoice_no": mtc.invoice.invoice_no,
            "customer_name": mtc.invoice.customer_name
        }
    }


# --------------------------------------------------
# Save Items (staging save — does NOT attest)
# Replaces all existing items for this MTC with the new array.
# --------------------------------------------------
@router.post("/{mtc_id}/items")
def save_items(
    mtc_id: int,
    payload: ItemsSaveRequest,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    mtc = db.query(MTC).filter(MTC.id == mtc_id).first()
    if not mtc:
        raise HTTPException(status_code=404, detail="MTC not found")

    if mtc.status == MTCStatus.attested:
        raise HTTPException(status_code=400, detail="Cannot edit items on an already-attested MTC")

    db.query(Item).filter(Item.mtc_id == mtc_id).delete()

    for item_data in payload.items:
        item = Item(
            invoice_id=mtc.invoice_id,
            mtc_id=mtc.id,
            **item_data.dict()
        )
        db.add(item)

    db.commit()

    return {"message": f"{len(payload.items)} item(s) saved", "mtc_id": mtc_id}


# --------------------------------------------------
# Get Items for an MTC (so Item Entry screen can reload state)
# --------------------------------------------------
@router.get("/{mtc_id}/items")
def get_items(
    mtc_id: int,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    mtc = db.query(MTC).filter(MTC.id == mtc_id).first()
    if not mtc:
        raise HTTPException(status_code=404, detail="MTC not found")

    items = db.query(Item).filter(Item.mtc_id == mtc_id).all()

    return [
        {
            "id": i.id,
            "wootz_sku": i.wootz_sku,
            "wootz_item_desc": i.wootz_item_desc,
            "po_line_no": i.po_line_no,
            "customer_part_no": i.customer_part_no,
            "customer_item_desc": i.customer_item_desc,
            "heat_no": i.heat_no,
            "lot_no": i.lot_no,
            "qty_supplied": float(i.qty_supplied) if i.qty_supplied is not None else None,
            "unique_serial_no": i.unique_serial_no,
            "uom": i.uom,
            "page_start": i.page_start,
            "page_end": i.page_end
        }
        for i in items
    ]


# --------------------------------------------------
# View Original PDF
# --------------------------------------------------
@router.get("/{mtc_id}/file")
async def view_mtc_pdf(
    mtc_id: int,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    mtc = db.query(MTC).filter(MTC.id == mtc_id).first()
    if not mtc:
        raise HTTPException(status_code=404, detail="MTC not found")

    try:
        pdf_bytes = await download_file(mtc.original_file_key)
    except SharePointFileNotFound:
        raise HTTPException(
            status_code=410,
            detail="The original file is missing from SharePoint. It may have been deleted or moved."
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to retrieve PDF: {e}")

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "inline"}
    )


# --------------------------------------------------
# View Attested PDF
# --------------------------------------------------
@router.get("/{mtc_id}/attested-file")
async def view_attested_pdf(
    mtc_id: int,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    mtc = db.query(MTC).filter(MTC.id == mtc_id).first()
    if not mtc:
        raise HTTPException(status_code=404, detail="MTC not found")
    if not mtc.attested_file_key:
        raise HTTPException(status_code=400, detail="MTC has not been attested yet")

    try:
        pdf_bytes = await download_file(mtc.attested_file_key)
    except SharePointFileNotFound:
        raise HTTPException(
            status_code=410,
            detail="The attested file is missing from SharePoint. It may have been deleted or moved."
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to retrieve PDF: {e}")

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "inline"}
    )


# # --------------------------------------------------
# # Close MTC manually
# # --------------------------------------------------
# @router.post("/{mtc_id}/close")
# def close_mtc(
#     mtc_id: int,
#     db: Session = Depends(get_db),
#     current_admin: AdminUser = Depends(get_current_admin)
# ):
#     mtc = (
#         db.query(MTC)
#         .filter(MTC.id == mtc_id)
#         .first()
#     )

#     if not mtc:
#         raise HTTPException(
#             status_code=404,
#             detail="MTC not found"
#         )

#     if mtc.status == "closed":
#         raise HTTPException(
#             status_code=400,
#             detail="MTC is already closed"
#         )

#     mtc.status = "closed"
#     db.commit()

#     return {
#         "message": "MTC closed successfully",
#         "mtc_id": mtc_id
#     }