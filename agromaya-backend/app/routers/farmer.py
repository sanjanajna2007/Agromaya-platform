import random
from collections import OrderedDict
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import current_farmer
from ..constants import CROPS
from ..database import get_db
from ..models import Farmer, Hub, Listing, Payment, Village
from ..schemas import ListingIn
from ..serializers import farmer_out, hub_out, id_key, listing_out, next_id, num, payment_out, today, village_out

router = APIRouter(prefix="/farmer", tags=["farmer"])


@router.get("/me")
def me(farmer: Farmer = Depends(current_farmer)):
    return farmer_out(farmer)


@router.get("/listings")
def my_listings(farmer: Farmer = Depends(current_farmer), db: Session = Depends(get_db)):
    rows = db.query(Listing).filter(Listing.farmer_id == farmer.id).all()
    rows.sort(key=id_key, reverse=True)  # newest first
    return [listing_out(l, {farmer.id: farmer}) for l in rows]


@router.post("/listings", status_code=201)
def add_listing(data: ListingIn, farmer: Farmer = Depends(current_farmer), db: Session = Depends(get_db)):
    if data.crop not in CROPS:
        raise HTTPException(400, "Unknown residue type.")
    village = db.query(Village).filter(Village.name == farmer.village).first()
    if village is None:
        raise HTTPException(400, "Your village is not set up correctly.")
    listing = Listing(
        id=next_id(db, Listing, "L", 2000), farmer_id=farmer.id, crop=data.crop,
        quantity_ton=data.quantityTon, price_per_ton=data.pricePerTon, status="Available", listed_on=today(),
        lat=village.lat + random.uniform(-0.01, 0.01), lng=village.lng + random.uniform(-0.01, 0.01),
    )
    db.add(listing)
    db.commit()
    return listing_out(listing, {farmer.id: farmer})


@router.delete("/listings/{listing_id}")
def cancel_listing(listing_id: str, farmer: Farmer = Depends(current_farmer), db: Session = Depends(get_db)):
    listing = db.query(Listing).filter(Listing.id == listing_id, Listing.farmer_id == farmer.id).first()
    if listing is None:
        raise HTTPException(404, "Listing not found.")
    if listing.status != "Available":
        raise HTTPException(400, "Only listings that are still Available can be removed.")
    db.delete(listing)
    db.commit()
    return {"ok": True}


@router.get("/earnings")
def earnings(farmer: Farmer = Depends(current_farmer), db: Session = Depends(get_db)):
    payments = db.query(Payment).filter(Payment.farmer_id == farmer.id).all()
    payments.sort(key=lambda p: (p.date, id_key(p)), reverse=True)

    # last 6 calendar months, oldest first, counting Paid payments only
    t = date.today()
    months = OrderedDict()
    y, m = t.year, t.month
    keys = []
    for _ in range(6):
        keys.append((y, m))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    for (yy, mm) in reversed(keys):
        months[f"{yy}-{mm:02d}"] = {"month": date(yy, mm, 1).strftime("%b"), "earnings": 0}
    for p in payments:
        if p.status == "Paid" and p.date[:7] in months:
            months[p.date[:7]]["earnings"] += p.amount
    monthly = [{"month": v["month"], "earnings": num(v["earnings"])} for v in months.values()]

    return {
        "payments": [payment_out(p) for p in payments],
        "monthly": monthly,
        "totalPaid": num(sum(p.amount for p in payments if p.status == "Paid")),
        "totalPending": num(sum(p.amount for p in payments if p.status == "Pending")),
    }


@router.get("/nearby-buyers")
def nearby_buyers(farmer: Farmer = Depends(current_farmer), db: Session = Depends(get_db)):
    home = db.query(Village).filter(Village.name == farmer.village).first()
    if home is None:
        raise HTTPException(400, "Your village is not set up correctly.")
    return {"hubs": [hub_out(h) for h in db.query(Hub).order_by(Hub.id).all()], "home": village_out(home)}
