from sqlalchemy import JSON, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base

# Dates are stored as ISO strings ("2026-11-05") because that is exactly what the frontend uses.


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(150))
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(20))  # company | panchayat | farmer
    org: Mapped[str] = mapped_column(String(200), default="")
    phone: Mapped[str] = mapped_column(String(30), default="")


class Village(Base):
    __tablename__ = "villages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    taluk: Mapped[str] = mapped_column(String(100))
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)


class Hub(Base):
    __tablename__ = "hubs"
    id: Mapped[str] = mapped_column(String(10), primary_key=True)  # H1, H2...
    name: Mapped[str] = mapped_column(String(150))
    type: Mapped[str] = mapped_column(String(50))  # Plant | Collection Hub
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)


class Farmer(Base):
    __tablename__ = "farmers"
    id: Mapped[str] = mapped_column(String(10), primary_key=True)  # F100, F101...
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, unique=True)
    name: Mapped[str] = mapped_column(String(150))
    village: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str] = mapped_column(String(30), default="")
    land_acres: Mapped[float] = mapped_column(Float, default=0)
    crops: Mapped[list] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(20), default="Pending")  # Verified | Pending | Rejected
    joined: Mapped[str] = mapped_column(String(10))


class Listing(Base):
    __tablename__ = "listings"
    id: Mapped[str] = mapped_column(String(10), primary_key=True)  # L2000...
    farmer_id: Mapped[str] = mapped_column(ForeignKey("farmers.id"), index=True)
    crop: Mapped[str] = mapped_column(String(50))
    quantity_ton: Mapped[float] = mapped_column(Float)
    price_per_ton: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(30), default="Available")  # Available | Pickup Scheduled | Collected
    listed_on: Mapped[str] = mapped_column(String(10))
    pickup_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)


class Batch(Base):
    __tablename__ = "batches"
    id: Mapped[str] = mapped_column(String(10), primary_key=True)  # B-1042...
    feedstock: Mapped[str] = mapped_column(String(50))
    input_ton: Mapped[float] = mapped_column(Float)
    output_ton: Mapped[float] = mapped_column(Float)
    temp_c: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(30), default="Pyrolysis")
    date: Mapped[str] = mapped_column(String(10))


class Alert(Base):
    __tablename__ = "alerts"
    id: Mapped[str] = mapped_column(String(10), primary_key=True)  # A1...
    village: Mapped[str] = mapped_column(String(100))
    date: Mapped[str] = mapped_column(String(10))
    severity: Mapped[str] = mapped_column(String(10))  # Low | Medium | High
    area_acres: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(10), default="Open")  # Open | Resolved
    note: Mapped[str] = mapped_column(String(500), default="")


class Payment(Base):
    __tablename__ = "payments"
    id: Mapped[str] = mapped_column(String(10), primary_key=True)  # P-901...
    farmer_id: Mapped[str] = mapped_column(ForeignKey("farmers.id"), index=True)
    listing_id: Mapped[str | None] = mapped_column(ForeignKey("listings.id"), nullable=True)
    date: Mapped[str] = mapped_column(String(10))
    crop: Mapped[str] = mapped_column(String(50))
    quantity_ton: Mapped[float] = mapped_column(Float)
    amount: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(10), default="Pending")  # Paid | Pending


class MonthlyStat(Base):
    """Company-wide monthly totals shown on the company and panchayat dashboards."""
    __tablename__ = "monthly_stats"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    month: Mapped[str] = mapped_column(String(10))
    collected: Mapped[float] = mapped_column(Float)
    biochar: Mapped[float] = mapped_column(Float)
    credits: Mapped[float] = mapped_column(Float)
    burning: Mapped[float] = mapped_column(Float)
    earnings: Mapped[float] = mapped_column(Float)
