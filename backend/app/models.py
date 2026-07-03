# from sqlalchemy import (
#     Column,
#     Integer,
#     String,
#     Text,
#     Numeric,
#     TIMESTAMP,
#     ForeignKey
# )
# from sqlalchemy.dialects.postgresql import UUID
# from sqlalchemy.orm import relationship
# from sqlalchemy.sql import func

# import uuid

# from app.database import Base


# class AdminUser(Base):
#     __tablename__ = "admin_user"

#     id = Column(Integer, primary_key=True, index=True)
#     username = Column(String(100), unique=True, nullable=False)
#     password_hash = Column(Text, nullable=False)
#     full_name = Column(String(255))
#     created_at = Column(TIMESTAMP, server_default=func.now())


# class Order(Base):
#     __tablename__ = "orders"

#     id = Column(Integer, primary_key=True, index=True)
#     order_number = Column(String(100))
#     po_number = Column(String(100))
#     invoice_number = Column(String(100))
#     odoo_order_ref = Column(String(100))
#     created_at = Column(TIMESTAMP, server_default=func.now())

#     items = relationship(
#         "OrderItem",
#         back_populates="order"
#     )


# class OrderItem(Base):
#     __tablename__ = "order_items"

#     id = Column(Integer, primary_key=True, index=True)

#     order_id = Column(
#         Integer,
#         ForeignKey("orders.id")
#     )

#     description = Column(Text)

#     quantity = Column(Numeric)

#     heat_number = Column(String(100))

#     order = relationship(
#         "Order",
#         back_populates="items"
#     )

#     mtc = relationship(
#         "MTC",
#         back_populates="order_item"
#     )


# class MTC(Base):
#     __tablename__ = "mtc"

#     id = Column(Integer, primary_key=True, index=True)

#     order_item_id = Column(
#         Integer,
#         ForeignKey("order_items.id"),
#         nullable=True
#     )

#     original_filename = Column(        # ADD THIS
#         String(255),
#         nullable=True
#     )

#     original_file_key = Column(
#         Text,
#         nullable=False
#     )

#     storage_provider = Column(
#         String(50),
#         nullable=False,
#         default="local"
#     )

#     status = Column(
#         String(50),
#         default="pending"
#     )

#     pulled_at = Column(
#         TIMESTAMP,
#         server_default=func.now()
#     )

#     pulled_by = Column(
#         Integer,
#         ForeignKey("admin_user.id"),
#         nullable=True
#     )

#     order_item = relationship(
#         "OrderItem",
#         back_populates="mtc"
#     )

#     attested_certificates = relationship(
#         "AttestedCertificate",
#         back_populates="mtc"
#     )


# class AttestedCertificate(Base):
#     __tablename__ = "attested_certificate"

#     id = Column(Integer, primary_key=True, index=True)

#     verification_uuid = Column(
#         UUID(as_uuid=True),
#         unique=True,
#         nullable=False,
#         default=uuid.uuid4
#     )

#     mtc_id = Column(
#         Integer,
#         ForeignKey("mtc.id")
#     )

#     attested_file_key = Column(
#         Text,
#         nullable=False
#     )

#     storage_provider = Column(
#         String(50),
#         nullable=False,
#         default="local"
#     )

#     attested_at = Column(
#         TIMESTAMP,
#         server_default=func.now()
#     )

#     attested_by = Column(
#         Integer,
#         ForeignKey("admin_user.id")
#     )

#     mtc = relationship(
#         "MTC",
#         back_populates="attested_certificates"
#     )

# models.py
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Numeric,
    Date,
    TIMESTAMP,
    ForeignKey,
    Enum
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

import uuid
import enum

from app.database import Base


class MTCStatus(str, enum.Enum):
    pending = "Pending"
    attested = "Attested"


class AdminUser(Base):
    __tablename__ = "admin_user"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(150))
    created_at = Column(TIMESTAMP, server_default=func.now())

    uploaded_mtcs = relationship(
        "MTC",
        foreign_keys="MTC.uploaded_by",
        back_populates="uploader"
    )
    attested_mtcs = relationship(
        "MTC",
        foreign_keys="MTC.attested_by",
        back_populates="attester"
    )


class Invoice(Base):
    __tablename__ = "invoice"

    id = Column(Integer, primary_key=True, index=True)
    invoice_no = Column(String(100))
    invoice_date = Column(Date)
    customer_po_no = Column(String(100))
    customer_po_date = Column(Date)
    customer_name = Column(String(255))
    created_at = Column(TIMESTAMP, server_default=func.now())

    mtcs = relationship(
        "MTC",
        back_populates="invoice",
        cascade="all, delete-orphan"
    )
    items = relationship(
        "Item",
        back_populates="invoice"
    )


class MTC(Base):
    __tablename__ = "mtc"

    id = Column(Integer, primary_key=True, index=True)

    invoice_id = Column(
        Integer,
        ForeignKey("invoice.id"),
        nullable=False
    )

    original_filename = Column(        # ADD THIS
        String(255),
        nullable=True
    )

    original_file_key = Column(String(500), nullable=False)
    attested_file_key = Column(String(500), nullable=True)
    storage_provider = Column(String(50), nullable=False, default="sharepoint")

    verification_uuid = Column(
        UUID(as_uuid=True),
        unique=True,
        nullable=True,   
        default=None
    )

    status = Column(
        Enum(MTCStatus, name="mtc_status"),
        default=MTCStatus.pending,
        nullable=False
    )

    uploaded_at = Column(TIMESTAMP, server_default=func.now())
    uploaded_by = Column(Integer, ForeignKey("admin_user.id"), nullable=False)

    attested_at = Column(TIMESTAMP, nullable=True)
    attested_by = Column(Integer, ForeignKey("admin_user.id"), nullable=True)

    invoice = relationship("Invoice", back_populates="mtcs")
    items = relationship("Item", back_populates="mtc", cascade="all, delete-orphan")

    uploader = relationship(
        "AdminUser",
        foreign_keys=[uploaded_by],
        back_populates="uploaded_mtcs"
    )
    attester = relationship(
        "AdminUser",
        foreign_keys=[attested_by],
        back_populates="attested_mtcs"
    )


class Item(Base):
    __tablename__ = "item"

    id = Column(Integer, primary_key=True, index=True)

    invoice_id = Column(Integer, ForeignKey("invoice.id"), nullable=False)
    mtc_id = Column(Integer, ForeignKey("mtc.id"), nullable=False)

    wootz_sku = Column(String(100))
    wootz_item_desc = Column(Text)
    po_line_no = Column(String(100))
    customer_part_no = Column(String(100))
    customer_item_desc = Column(Text)
    heat_no = Column(String(100))
    lot_no = Column(String(100))
    qty_supplied = Column(Numeric(12, 2))
    unique_serial_no = Column(String(100))
    uom = Column(String(50))
    page_start = Column(Integer)
    page_end = Column(Integer)
    created_at = Column(TIMESTAMP, server_default=func.now())

    invoice = relationship("Invoice", back_populates="items")
    mtc = relationship("MTC", back_populates="items")