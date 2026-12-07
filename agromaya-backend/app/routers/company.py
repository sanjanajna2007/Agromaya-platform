from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import require_role
from ..constants import CROPS
from ..database import get_db
from ..models import Batch, Farmer, Hub, Listing, MonthlyStat, Payment
from ..schemas import BatchIn, PickupIn
from ..serializers import batch_out, farmers_by_id, hub_out, id_key, listing_out, next_id, num, today

router = APIRouter(prefix="/company", tags=["company"], dependencies=[Depends(require_role("company"))])


def monthly_rows(db: Session) -> list:
    rows = db.query(MonthlyStat).order_by(MonthlyStat.id).all()
    return [
        {"month": r.month, "collected": num(r.collected), "biochar": num(r.biochar),
         "credits": num(r.credits), "burning": num(r.burning), "earnings": num(r.earnings)}
        for r in rows
    ]


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    monthly = monthly_rows(db)
    listings = db.query(Listing).all()
    share = {}
    for l in listings:
        share[l.crop] = share.get(l.crop, 0) + l.quantity_ton
    batches = db.query(Batch).all()
    batches.sort(key=id_key)
    return {
        "stats": {
            "residueTon": round(sum(m["collected"] for m in monthly)),
            "biocharTon": round(sum(m["biochar"] for m in monthly)),
            "credits": sum(m["credits"] for m in monthly),
            "farmers": db.query(Farmer).filter(Farmer.status == "Verified").count(),
            "pending": sum(1 for l in listings if l.status == "Available"),
        },
        "monthly": monthly,
        "feedstockShare": [{"name": k, "value": round(v, 1)} for k, v in share.items()],
        "recentBatches": [batch_out(b) for b in reversed(batches[-3:])],
    }


@router.get("/listings")
def listings(db: Session = Depends(get_db)):
    farmers = farmers_by_id(db)
    rows = db.query(Listing).all()
    rows.sort(key=id_key)
    return [listing_out(l, farmers) for l in rows]


@router.post("/listings/{listing_id}/pickup")
def request_pickup(listing_id: str, data: PickupIn, db: Session = Depends(get_db)):
    l = db.get(Listing, listing_id)
    if l is None:
        raise HTTPException(404, "Listing not found.")
    if l.status != "Available":
        raise HTTPException(400, "Pickup can only be requested for Available listings.")
    l.status = "Pickup Scheduled"
    l.pickup_date = data.pickupDate
    # a pending payment is created for the farmer; it becomes Paid when collected
    db.add(Payment(
        id=next_id(db, Payment, "P-", 901), farmer_id=l.farmer_id, listing_id=l.id, date=data.pickupDate,
        crop=l.crop, quantity_ton=l.quantity_ton, amount=round(l.quantity_ton * l.price_per_ton), status="Pending",
    ))
    db.commit()
    return listing_out(l, farmers_by_id(db))


@router.post("/listings/{listing_id}/collected")
def mark_collected(listing_id: str, db: Session = Depends(get_db)):
    l = db.get(Listing, listing_id)
    if l is None:
        raise HTTPException(404, "Listing not found.")
    if l.status != "Pickup Scheduled":
        raise HTTPException(400, "Only listings with a scheduled pickup can be marked as collected.")
    l.status = "Collected"
    for p in db.query(Payment).filter(Payment.listing_id == l.id).all():
        p.status = "Paid"
        p.date = today()
    db.commit()
    return listing_out(l, farmers_by_id(db))


@router.get("/batches")
def batches(db: Session = Depends(get_db)):
    rows = db.query(Batch).all()
    rows.sort(key=id_key)
    return [batch_out(b) for b in rows]


@router.post("/batches", status_code=201)
def add_batch(data: BatchIn, db: Session = Depends(get_db)):
    if data.feedstock not in CROPS:
        raise HTTPException(400, "Unknown feedstock.")
    b = Batch(
        id=next_id(db, Batch, "B-", 1042), feedstock=data.feedstock, input_ton=data.inputTon,
        output_ton=round(data.inputTon * 0.31, 1), temp_c=data.tempC, status="Pyrolysis", date=today(),
    )
    db.add(b)
    db.commit()
    return batch_out(b)


@router.get("/hubs")
def hubs(db: Session = Depends(get_db)):
    return [hub_out(h) for h in db.query(Hub).order_by(Hub.id).all()]
