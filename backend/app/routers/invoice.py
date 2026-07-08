# invoice.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from pydantic import BaseModel
from typing import Optional
from datetime import date

from app.database import get_db
from app.models import MTC, Invoice, Item, AdminUser, MTCStatus  # updated import line
from app.core.auth import get_current_admin

router = APIRouter(prefix="/invoice", tags=["invoice"])


# --------------------------------------------------
# Schemas
# --------------------------------------------------
class InvoiceCreate(BaseModel):
    invoice_no: str
    invoice_date: Optional[date] = None
    customer_po_no: Optional[str] = None
    customer_po_date: Optional[date] = None
    customer_name: str


# --------------------------------------------------
# Create Invoice
# --------------------------------------------------
@router.post("/")
def create_invoice(
    payload: InvoiceCreate,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    invoice = Invoice(
        invoice_no=payload.invoice_no,
        invoice_date=payload.invoice_date,
        customer_po_no=payload.customer_po_no,
        customer_po_date=payload.customer_po_date,
        customer_name=payload.customer_name
    )
    db.add(invoice)
    db.commit()
    db.refresh(invoice)

    return {
        "id": invoice.id,
        "invoice_no": invoice.invoice_no,
        "customer_name": invoice.customer_name
    }


# --------------------------------------------------
# List Invoices (with MTC rollup status)
# --------------------------------------------------
@router.get("/")
def list_invoices(
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    invoices = (
        db.query(Invoice)
        .options(joinedload(Invoice.mtcs))
        .order_by(Invoice.created_at.desc())
        .all()
    )

    result = []
    for inv in invoices:
        total = len(inv.mtcs)
        attested = sum(1 for m in inv.mtcs if m.status == MTCStatus.attested)
        pending = total - attested

        if total == 0:
            summary = None
        else:
            parts = []
            if attested:
                parts.append(f"{attested} Endorsed")
            if pending:
                parts.append(f"{pending} Pending")
            summary = f"{total} MTC{'s' if total != 1 else ''} — " + ", ".join(parts)

        result.append({
            "id": inv.id,
            "invoice_no": inv.invoice_no,
            "invoice_date": inv.invoice_date.isoformat() if inv.invoice_date else None,
            "customer_po_no": inv.customer_po_no,
            "customer_po_date": inv.customer_po_date.isoformat() if inv.customer_po_date else None,
            "customer_name": inv.customer_name,
            "mtc_summary": summary
        })

    return result


# --------------------------------------------------
# Get Single Invoice + its MTC cards
# --------------------------------------------------
@router.get("/{invoice_id}")
def get_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin)
):
    invoice = (
        db.query(Invoice)
        .options(joinedload(Invoice.mtcs))
        .filter(Invoice.id == invoice_id)
        .first()
    )

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    sorted_mtcs = sorted(invoice.mtcs, key=lambda m: m.uploaded_at, reverse=True)

    return {
        "id": invoice.id,
        "invoice_no": invoice.invoice_no,
        "invoice_date": invoice.invoice_date.isoformat() if invoice.invoice_date else None,
        "customer_po_no": invoice.customer_po_no,
        "customer_po_date": invoice.customer_po_date.isoformat() if invoice.customer_po_date else None,
        "customer_name": invoice.customer_name,
        "mtcs": [
            {
                "id": m.id,
                "original_filename": m.original_filename,
                "status": m.status.value,
                "uploaded_at": m.uploaded_at,
                "attested_at": m.attested_at,
                "verification_uuid": str(m.verification_uuid) if m.verification_uuid else None
            }
            for m in sorted_mtcs
        ]
    }
