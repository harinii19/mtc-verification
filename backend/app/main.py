# from fastapi import FastAPI, Depends, HTTPException
# from fastapi.responses import Response
# from sqlalchemy.orm import Session
# from uuid import UUID
# from app.database import engine, Base, get_db
# import app.models
# from app.models import AttestedCertificate
# from app.routers import auth, mtc, orders, attest
# import os

# from fastapi.middleware.cors import CORSMiddleware

# Base.metadata.create_all(bind=engine)

# app = FastAPI(title="MTC Verification System")

# # To avoid cors error
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:5173"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.include_router(auth.router)
# app.include_router(mtc.router)
# app.include_router(orders.router)
# app.include_router(attest.router)

# @app.get("/")
# def root():
#     return {"message": "MTC Verification Backend Running"}


# # --------------------------------------------------
# # public verify endpoint no login needed
# # customer view
# # --------------------------------------------------
# @app.get("/verify/{verification_uuid}")
# def verify_certificate(
#     verification_uuid: UUID,
#     db: Session = Depends(get_db)
# ):
#     cert = db.query(AttestedCertificate).filter(
#         AttestedCertificate.verification_uuid == verification_uuid
#     ).first()

#     if not cert:
#         raise HTTPException(status_code=404, detail="Invalid certificate")

#     if not os.path.exists(cert.attested_file_key):
#         raise HTTPException(status_code=404, detail="Attested PDF not found")

#     with open(cert.attested_file_key, "rb") as f:
#         pdf_bytes = f.read()

#     return Response(
#         content=pdf_bytes,
#         media_type="application/pdf",
#         headers={"Content-Disposition": "inline"}
#     )

# main.py
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from uuid import UUID
from app.database import engine, Base, get_db
import app.models
from app.models import MTC
from app.routers import auth, mtc, invoice, attest
from app.utils.sharepoint import download_file, SharePointFileNotFound

from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
Base.metadata.create_all(bind=engine)

app = FastAPI(title="MTC Verification System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(mtc.router)
app.include_router(invoice.router)
app.include_router(attest.router)


@app.get("/")
def root():
    return {"message": "MTC Verification Backend Running"}


# --------------------------------------------------
# Public verify endpoint — no login needed, customer view
# --------------------------------------------------
@app.get("/verify/{verification_uuid}")
async def verify_certificate(
    verification_uuid: UUID,
    db: Session = Depends(get_db)
):
    mtc_row = db.query(MTC).filter(
        MTC.verification_uuid == verification_uuid
    ).first()

    if not mtc_row or not mtc_row.attested_file_key:
        raise HTTPException(status_code=404, detail="Invalid certificate")

    try:
        pdf_bytes = await download_file(mtc_row.attested_file_key)
    except SharePointFileNotFound:
        raise HTTPException(status_code=404, detail="Certificate currently unavailable")
    except Exception:
        raise HTTPException(status_code=502, detail="Could not retrieve certificate")

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "inline"}
    )