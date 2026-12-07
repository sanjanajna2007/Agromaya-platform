"""Turn DB rows into the camelCase JSON shapes the React frontend expects."""
from datetime import date

from sqlalchemy.orm import Session

from .models import Alert, Batch, Farmer, Hub, Listing, Payment, User, Village


def num(x: float):
    """5.0 -> 5 so JSON looks like the old mock data."""
    return int(x) if float(x).is_integer() else round(float(x), 2)


def today() -> str:
    return date.today().isoformat()


def next_id(db: Session, model, prefix: str, start: int) -> str:
    """Next readable id like L2024, B-1047, A5, P-905."""
    nums = []
    for (i,) in db.query(model.id).all():
        digits = "".join(ch for ch in i if ch.isdigit())
        if digits:
            nums.append(int(digits))
    return f"{prefix}{(max(nums) + 1) if nums else start}"


def id_key(obj) -> int:
    return int("".join(ch for ch in obj.id if ch.isdigit()) or 0)


def user_out(user: User, db: Session) -> dict:
    out = {"name": user.name, "role": user.role, "org": user.org, "email": user.email}
    if user.role == "farmer":
        farmer = db.query(Farmer).filter(Farmer.user_id == user.id).first()
        if farmer:
            out["farmerId"] = farmer.id
    return out


def farmer_out(f: Farmer) -> dict:
    return {
        "id": f.id, "name": f.name, "village": f.village, "phone": f.phone,
        "landAcres": num(f.land_acres), "crops": f.crops or [], "status": f.status, "joined": f.joined,
    }


def listing_out(l: Listing, farmers: dict) -> dict:
    f = farmers.get(l.farmer_id)
    return {
        "id": l.id, "farmerId": l.farmer_id, "farmerName": f.name if f else "", "village": f.village if f else "",
        "crop": l.crop, "quantityTon": num(l.quantity_ton), "pricePerTon": num(l.price_per_ton),
        "status": l.status, "listedOn": l.listed_on, "pickupDate": l.pickup_date, "lat": l.lat, "lng": l.lng,
    }


def batch_out(b: Batch) -> dict:
    return {
        "id": b.id, "feedstock": b.feedstock, "inputTon": num(b.input_ton), "outputTon": num(b.output_ton),
        "tempC": num(b.temp_c), "status": b.status, "date": b.date,
    }


def alert_out(a: Alert) -> dict:
    return {
        "id": a.id, "village": a.village, "date": a.date, "severity": a.severity,
        "areaAcres": num(a.area_acres), "status": a.status, "note": a.note,
    }


def payment_out(p: Payment) -> dict:
    return {
        "id": p.id, "date": p.date, "crop": p.crop, "quantityTon": num(p.quantity_ton),
        "amount": num(p.amount), "status": p.status,
    }


def hub_out(h: Hub) -> dict:
    return {"id": h.id, "name": h.name, "lat": h.lat, "lng": h.lng, "type": h.type}


def village_out(v: Village) -> dict:
    return {"name": v.name, "lat": v.lat, "lng": v.lng, "taluk": v.taluk}


def farmers_by_id(db: Session) -> dict:
    return {f.id: f for f in db.query(Farmer).all()}
