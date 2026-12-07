"""Fills an empty database with the same sample data the frontend mocks used.
Runs automatically on first start. To reset: delete agromaya.db and start again, or run `python -m app.seed --reset`."""
import sys

from .auth import hash_password
from .constants import CROPS
from .database import Base, SessionLocal, engine
from .models import Alert, Batch, Farmer, Hub, Listing, MonthlyStat, Payment, User, Village

DEMO_PASSWORD = "demo123"

VILLAGES = [
    ("Bilikere", 12.3567, 76.2889, "Hunsur"), ("Hanagodu", 12.2751, 76.2405, "Hunsur"),
    ("Saligrama", 12.4783, 76.2444, "KR Nagar"), ("Chunchanakatte", 12.4528, 76.3312, "KR Nagar"),
    ("Dodda Kowlande", 12.1634, 76.6551, "Nanjangud"), ("Hullahalli", 12.0729, 76.7254, "Nanjangud"),
    ("Bannur", 12.3322, 76.8639, "T. Narasipura"), ("Kikkeri", 12.4339, 76.5667, "Pandavapura"),
]
HUBS = [
    ("H1", "Kaveri BioCarbon – Mysuru Plant", 12.2958, 76.6394, "Plant"),
    ("H2", "Nanjangud Collection Hub", 12.1186, 76.6812, "Collection Hub"),
    ("H3", "Hunsur Collection Hub", 12.3036, 76.2897, "Collection Hub"),
    ("H4", "KR Nagar Collection Hub", 12.4396, 76.3815, "Collection Hub"),
    ("H5", "Pandavapura Collection Hub", 12.4962, 76.6733, "Collection Hub"),
]
FARMER_NAMES = [
    "Ramesh Gowda", "Lakshmamma", "Manjunath K S", "Shivanna", "Savitha Devi", "Kumaraswamy", "Basavaraju",
    "Nagarathna", "Mahadevaswamy", "Puttaraju", "Geetha Bai", "Siddaraju", "Chandrappa", "Rathnamma", "Venkatesh Murthy",
]
BATCHES = [
    ("B-1042", "Paddy Straw", 20, 6.4, 520, "Ready", "2026-10-28"),
    ("B-1043", "Sugarcane Trash", 25, 8.1, 550, "Dispatched", "2026-10-30"),
    ("B-1044", "Coconut Husk", 15, 5.6, 600, "Cooling", "2026-11-02"),
    ("B-1045", "Maize Stalk", 18, 5.3, 500, "Pyrolysis", "2026-11-05"),
    ("B-1046", "Ragi Straw", 12, 3.7, 510, "Ready", "2026-11-06"),
]
MONTHLY = [
    ("May", 120, 38, 95, 14, 8200), ("Jun", 98, 31, 78, 6, 5400), ("Jul", 75, 24, 60, 4, 3100),
    ("Aug", 110, 36, 90, 5, 6700), ("Sep", 165, 54, 135, 9, 11800), ("Oct", 240, 79, 198, 22, 18500),
]
ALERTS = [
    ("A1", "Hanagodu", "2026-11-05", "High", 3.2, "Open", "Paddy stubble fire seen near tank bund."),
    ("A2", "Saligrama", "2026-11-04", "Medium", 1.5, "Open", "Satellite hotspot flagged, farmer contacted."),
    ("A3", "Bilikere", "2026-10-29", "Low", 0.6, "Resolved", "Small burn; farmer enrolled in pickup scheme."),
    ("A4", "Hullahalli", "2026-10-22", "High", 4.1, "Resolved", "Sugarcane trash burning stopped after counselling."),
]
PAYMENTS = [  # all belong to the demo farmer F100
    ("P-901", "2026-10-18", "Paddy Straw", 5.2, 4680, "Paid"),
    ("P-902", "2026-09-27", "Ragi Straw", 3.1, 2790, "Paid"),
    ("P-903", "2026-08-14", "Coconut Husk", 2.4, 3840, "Paid"),
    ("P-904", "2026-11-12", "Paddy Straw", 6.4, 6400, "Pending"),
]


def seed(db) -> None:
    pw = hash_password(DEMO_PASSWORD)
    db.add_all([Village(name=n, lat=a, lng=b, taluk=t) for n, a, b, t in VILLAGES])
    db.add_all([Hub(id=i, name=n, lat=a, lng=b, type=t) for i, n, a, b, t in HUBS])
    db.add_all([MonthlyStat(month=m, collected=c, biochar=b, credits=cr, burning=bu, earnings=e) for m, c, b, cr, bu, e in MONTHLY])
    db.add_all([Batch(id=i, feedstock=f, input_ton=a, output_ton=b, temp_c=t, status=s, date=d) for i, f, a, b, t, s, d in BATCHES])
    db.add_all([Alert(id=i, village=v, date=d, severity=sv, area_acres=a, status=s, note=n) for i, v, d, sv, a, s, n in ALERTS])

    # demo logins (password for all three: demo123)
    company = User(name="Kaveri BioCarbon Pvt Ltd", email="company@agromaya.in", password_hash=pw, role="company", org="Mysuru, Karnataka")
    panchayat = User(name="Bilikere Gram Panchayat", email="panchayat@agromaya.in", password_hash=pw, role="panchayat", org="Hunsur Taluk, Mysuru")
    farmer_user = User(name="Ramesh Gowda", email="farmer@agromaya.in", password_hash=pw, role="farmer", org="Bilikere village")
    db.add_all([company, panchayat, farmer_user])
    db.flush()

    farmers = []
    for i, name in enumerate(FARMER_NAMES):
        village = VILLAGES[i % len(VILLAGES)]
        status = "Pending" if i % 5 == 3 else ("Rejected" if i % 7 == 6 else "Verified")
        farmers.append(Farmer(
            id=f"F{100 + i}", user_id=farmer_user.id if i == 0 else None, name=name, village=village[0],
            phone=f"+91 98{str(45012300 + i * 7919)[:8]}", land_acres=[2.5, 4, 1.5, 6, 3, 8, 2, 5][i % 8],
            crops=[CROPS[i % 6], CROPS[(i + 2) % 6]], status=status,
            joined=f"2025-{(i % 12) + 1:02d}-{(i % 27) + 1:02d}",
        ))
    db.add_all(farmers)
    db.flush()

    statuses = ["Available", "Pickup Scheduled", "Collected", "Available", "Collected", "Available"]
    for i in range(24):
        f = farmers[i % len(farmers)]
        v = next(x for x in VILLAGES if x[0] == f.village)
        st = statuses[i % 6]
        db.add(Listing(
            id=f"L{2000 + i}", farmer_id=f.id, crop=CROPS[(i * 5) % 6],
            quantity_ton=[3.5, 8, 5.2, 12, 2.8, 6.4][i % 6], price_per_ton=[1100, 1400, 900, 1250, 1600, 1000][i % 6],
            status=st, listed_on=f"2026-10-{(i % 28) + 1:02d}", pickup_date="2026-11-12" if st == "Pickup Scheduled" else None,
            lat=v[1] + ((i % 5) - 2) * 0.006, lng=v[2] + ((i % 3) - 1) * 0.007,
        ))
    db.add_all([Payment(id=i, farmer_id="F100", date=d, crop=c, quantity_ton=q, amount=a, status=s) for i, d, c, q, a, s in PAYMENTS])
    db.commit()


def init_db(reset: bool = False) -> None:
    if reset:
        Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.query(User).count() == 0:
            seed(db)
            print("Database seeded with demo data.")


if __name__ == "__main__":
    init_db(reset="--reset" in sys.argv)
