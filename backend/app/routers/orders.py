from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.database import get_db
from app.models import Order, OrderItem, MTC
from app.routers.mtc import get_current_admin

router = APIRouter(prefix="/orders", tags=["orders"])


# --------------------------------------------------
# Pydantic Schemas
# --------------------------------------------------
class OrderItemCreate(BaseModel):
    description: str
    quantity: float
    heat_number: Optional[str] = None

class OrderCreate(BaseModel):
    order_number: str
    po_number: str
    invoice_number: Optional[str] = None
    items: List[OrderItemCreate]


# --------------------------------------------------
# Create Order with Line Items
# --------------------------------------------------
@router.post("/")
def create_order(
    payload: OrderCreate,
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin)
):
    order = Order(
        order_number=payload.order_number,
        po_number=payload.po_number,
        invoice_number=payload.invoice_number,
    )
    db.add(order)
    db.flush()  # gets the order.id without committing

    for item in payload.items:
        order_item = OrderItem(
            order_id=order.id,
            description=item.description,
            quantity=item.quantity,
            heat_number=item.heat_number
        )
        db.add(order_item)

    db.commit()
    db.refresh(order)

    return {
        "message": "Order created successfully",
        "order_id": order.id,
        "order_number": order.order_number,
        "items_count": len(payload.items)
    }


# --------------------------------------------------
# Get All Orders
# --------------------------------------------------
@router.get("/")
def get_orders(
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin)
):
    orders = db.query(Order).all()

    return [
        {
            "id": order.id,
            "order_number": order.order_number,
            "po_number": order.po_number,
            "invoice_number": order.invoice_number,
            "items_count": len(order.items),
            "created_at": order.created_at
        }
        for order in orders
    ]


# --------------------------------------------------
# Get Single Order with Line Items
# --------------------------------------------------
@router.get("/{order_id}")
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin)
):
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return {
        "id": order.id,
        "order_number": order.order_number,
        "po_number": order.po_number,
        "invoice_number": order.invoice_number,
        "created_at": order.created_at,
        "items": [
            {
                "id": item.id,
                "description": item.description,
                "quantity": float(item.quantity),
                "heat_number": item.heat_number
            }
            for item in order.items
        ]
    }


# --------------------------------------------------
# Link MTC to an Order Item
# --------------------------------------------------
@router.post("/{order_id}/items/{item_id}/link-mtc/{mtc_id}")
def link_mtc_to_item(
    order_id: int,
    item_id: int,
    mtc_id: int,
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin)
):
    item = db.query(OrderItem).filter(
        OrderItem.id == item_id,
        OrderItem.order_id == order_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Order item not found")

    mtc = db.query(MTC).filter(MTC.id == mtc_id).first()

    if not mtc:
        raise HTTPException(status_code=404, detail="MTC not found")

    if mtc.status != "pending":
        raise HTTPException(status_code=400, detail="MTC is not pending")

    mtc.order_item_id = item.id
    db.commit()

    return {
        "message": "MTC linked to order item successfully",
        "mtc_id": mtc_id,
        "order_item_id": item_id
    }