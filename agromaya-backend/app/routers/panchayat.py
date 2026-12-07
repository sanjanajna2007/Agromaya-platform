from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import require_role
from ..database import get_db
from ..models import Alert, Farmer, Listing, Village
from ..schemas import AlertIn, FarmerStatusIn
from ..serializers import alert_out, farmer_out, id_key, next_id, num, today
from .company import monthly_rows

router = APIRouter(prefix="/panchayat", tags=["panchayat"], dependencies=[Depends(require_role("panchayat"))])


def village_residue(db: Session) -> list:
    listings = db.query(Listing).all()
    farmers = {f.id: f for f in db.query(Farmer).all()}
    out = []
    for v in db.query(Village).order_by(Village.id).all():
        rows = [l for l in listings if farmers.get(l.farmer_id) and farmers[l.farmer_id].village == v.name]
        crops = []
        for r in rows:
            if r.crop not in crops:
                crops.append(r.crop)
        out.append({"name": v.name, "lat": v.lat, "lng": v.lng, "taluk": v.taluk,
                    "tons": round(sum(r.quantity_ton for r in rows), 1), "crops": crops})
    return out


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    farmers = db.query(Farmer).all()
    return {
        "stats": {
            "farmers": len(farmers),
            "verified": sum(1 for f in farmers if f.status == "Verified"),
            "pending": sum(1 for f in farmers if f.status == "Pending"),
            "openAlerts": db.query(Alert).filter(Alert.status == "Open").count(),
            "residueTon": round(sum(l.quantity_ton for l in db.query(Listing).all()), 1),
        },
        "monthly": monthly_rows(db),
        "villageResidue": village_residue(db),
    }


@router.get("/village-residue")
def get_village_residue(db: Session = Depends(get_db)):
    return village_residue(db)


@router.get("/farmers")
def farmers(db: Session = Depends(get_db)):
    rows = db.query(Farmer).all()
    rows.sort(key=id_key)
    return [farmer_out(f) for f in rows]


@router.patch("/farmers/{farmer_id}")
def update_farmer(farmer_id: str, data: FarmerStatusIn, db: Session = Depends(get_db)):
    f = db.get(Farmer, farmer_id)
    if f is None:
        raise HTTPException(404, "Farmer not found.")
    f.status = data.status
    db.commit()
    return farmer_out(f)


@router.get("/alerts")
def alerts(db: Session = Depends(get_db)):
    rows = db.query(Alert).all()
    rows.sort(key=lambda a: (a.date, id_key(a)), reverse=True)
    return [alert_out(a) for a in rows]


@router.post("/alerts", status_code=201)
def report_alert(data: AlertIn, db: Session = Depends(get_db)):
    if not db.query(Village).filter(Village.name == data.village).first():
        raise HTTPException(400, "Unknown village.")
    a = Alert(id=next_id(db, Alert, "A", 1), village=data.village, date=today(), severity=data.severity,
              area_acres=data.areaAcres, status="Open", note=data.note.strip())
    db.add(a)
    db.commit()
    return alert_out(a)


@router.post("/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: str, db: Session = Depends(get_db)):
    a = db.get(Alert, alert_id)
    if a is None:
        raise HTTPException(404, "Alert not found.")
    a.status = "Resolved"
    db.commit()
    return alert_out(a)
