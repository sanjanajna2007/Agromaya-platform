from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field


class LoginIn(BaseModel):
    role: Literal["company", "panchayat", "farmer"]
    email: EmailStr
    password: str = Field(min_length=1)


class RegisterIn(BaseModel):
    role: Literal["company", "panchayat", "farmer"]
    name: str = Field(min_length=1, max_length=150)
    email: EmailStr
    password: str = Field(min_length=6, max_length=100)
    phone: Optional[str] = ""
    village: Optional[str] = ""  # farmer: village name | panchayat: taluk/district
    acres: Optional[float] = None
    gst: Optional[str] = ""


class ListingIn(BaseModel):
    crop: str
    quantityTon: float = Field(gt=0)
    pricePerTon: float = Field(gt=0)


class PickupIn(BaseModel):
    pickupDate: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")


class BatchIn(BaseModel):
    feedstock: str
    inputTon: float = Field(gt=0)
    tempC: float = Field(ge=350, le=800)


class FarmerStatusIn(BaseModel):
    status: Literal["Verified", "Pending", "Rejected"]


class AlertIn(BaseModel):
    village: str
    severity: Literal["Low", "Medium", "High"] = "Medium"
    areaAcres: float = Field(gt=0)
    note: str = ""
