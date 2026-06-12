from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Numeric,
    TIMESTAMP,
    ForeignKey
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

import uuid

from app.database import Base


class AdminUser(Base):
    __tablename__ = "admin_user"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    full_name = Column(String(255))
    created_at = Column(TIMESTAMP, server_default=func.now())


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(100))
    po_number = Column(String(100))
    invoice_number = Column(String(100))
    odoo_order_ref = Column(String(100))
    created_at = Column(TIMESTAMP, server_default=func.now())

    items = relationship(
        "OrderItem",
        back_populates="order"
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id")
    )

    description = Column(Text)

    quantity = Column(Numeric)

    heat_number = Column(String(100))

    order = relationship(
        "Order",
        back_populates="items"
    )

    mtc = relationship(
        "MTC",
        back_populates="order_item"
    )


class MTC(Base):
    __tablename__ = "mtc"

    id = Column(Integer, primary_key=True, index=True)

    order_item_id = Column(
        Integer,
        ForeignKey("order_items.id"),
        nullable=True
    )

    original_filename = Column(        # ADD THIS
        String(255),
        nullable=True
    )

    original_file_key = Column(
        Text,
        nullable=False
    )

    storage_provider = Column(
        String(50),
        nullable=False,
        default="local"
    )

    status = Column(
        String(50),
        default="pending"
    )

    pulled_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )

    pulled_by = Column(
        Integer,
        ForeignKey("admin_user.id"),
        nullable=True
    )

    order_item = relationship(
        "OrderItem",
        back_populates="mtc"
    )

    attested_certificates = relationship(
        "AttestedCertificate",
        back_populates="mtc"
    )


class AttestedCertificate(Base):
    __tablename__ = "attested_certificate"

    id = Column(Integer, primary_key=True, index=True)

    verification_uuid = Column(
        UUID(as_uuid=True),
        unique=True,
        nullable=False,
        default=uuid.uuid4
    )

    mtc_id = Column(
        Integer,
        ForeignKey("mtc.id")
    )

    attested_file_key = Column(
        Text,
        nullable=False
    )

    storage_provider = Column(
        String(50),
        nullable=False,
        default="local"
    )

    attested_at = Column(
        TIMESTAMP,
        server_default=func.now()
    )

    attested_by = Column(
        Integer,
        ForeignKey("admin_user.id")
    )

    mtc = relationship(
        "MTC",
        back_populates="attested_certificates"
    )