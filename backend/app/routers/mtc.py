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

# mtc.py
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File
)
from fastapi.responses import Response
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from jose import jwt, JWTError

from dotenv import load_dotenv

from app.database import get_db
from app.models import MTC, AdminUser
from app.utils.sharepoint import upload_to_pending, download_file  # NEW

import os
# import shutil

load_dotenv()

router = APIRouter(
    prefix="/mtc",
    tags=["mtc"]
)

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

PENDING_DIR = "storage/pending"

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


# --------------------------------------------------
# Get Current Logged-in Admin
# --------------------------------------------------
def get_current_admin(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        admin_id = payload.get("sub")

        if admin_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        admin = (
            db.query(AdminUser)
            .filter(AdminUser.id == int(admin_id))
            .first()
        )

        if not admin:
            raise HTTPException(
                status_code=401,
                detail="Admin not found"
            )

        return admin

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )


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

# --------------------------------------------------
# Upload MTC PDF — now goes to SharePoint
# --------------------------------------------------
@router.post("/upload")
async def upload_mtc(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # Create DB row first to get mtc.id
    mtc = MTC(
        original_file_key="temp",
        original_filename=file.filename,
        storage_provider="sharepoint",
        status="pending",
        pulled_by=current_admin.id
    )
    db.add(mtc)
    db.commit()
    db.refresh(mtc)

    # Read uploaded file into memory and push straight to SharePoint
    file_bytes = await file.read()
    MAX_SIZE = 20 * 1024 * 1024 #20mb
    if len(file_bytes) > MAX_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size exceeds the maximum limit of 20MB"
        )
    pending_filename = f"{mtc.id}_{file.filename}"

    try:
        item_id = await upload_to_pending(pending_filename, file_bytes)
    except Exception as e:
        db.delete(mtc)
        db.commit()
        raise HTTPException(status_code=502, detail=f"SharePoint upload failed: {e}")

    # Store SharePoint item ID instead of a disk path
    mtc.original_file_key = item_id
    db.commit()

    return {
        "message": "MTC uploaded successfully",
        "mtc_id": mtc.id,
        "original_filename": file.filename,
        "status": mtc.status
    }


# --------------------------------------------------
# List Pending MTCs
# --------------------------------------------------
@router.get("/pending")
def get_pending_mtcs(
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    mtcs = (
        db.query(MTC)
        .filter(MTC.status == "pending")
        .all()
    )

    return [
        {
            "id": mtc.id,
            "original_filename": mtc.original_filename,
            "status": mtc.status,
            "pulled_at": mtc.pulled_at
        }
        for mtc in mtcs
    ]


# --------------------------------------------------
# Get Single MTC
# --------------------------------------------------
@router.get("/{mtc_id}")
def get_mtc(
    mtc_id: int,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    mtc = (
        db.query(MTC)
        .filter(MTC.id == mtc_id)
        .first()
    )

    if not mtc:
        raise HTTPException(
            status_code=404,
            detail="MTC not found"
        )

    return {
        "id": mtc.id,
        "original_filename": mtc.original_filename,
        "status": mtc.status,
        "storage_provider": mtc.storage_provider,
        "pulled_at": mtc.pulled_at
    }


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

# --------------------------------------------------
# View PDF — now fetches from SharePoint
# --------------------------------------------------
@router.get("/{mtc_id}/file")
async def view_mtc_pdf(
    mtc_id: int,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    mtc = (
        db.query(MTC)
        .filter(MTC.id == mtc_id)
        .first()
    )
    if not mtc:
        raise HTTPException(
            status_code=404,
            detail="MTC not found"
        )
    try:
        pdf_bytes = await download_file(mtc.original_file_key)
    except Exception:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to retrieve PDF: {str(e)}"
        )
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