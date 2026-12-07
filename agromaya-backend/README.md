# AGROMAYA – Backend (FastAPI + SQLite)

## Run it

```bash
cd agromaya-backend
python -m venv .venv

# activate the environment
#   Windows (PowerShell):  .venv\Scripts\Activate.ps1
#   Windows (cmd):         .venv\Scripts\activate.bat
#   Mac / Linux:           source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env          # Windows: copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

On the first start it creates `agromaya.db` and fills it with demo data.

- API docs (try every endpoint here): http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

Then run the frontend (`npm run dev`) in the other folder. Its `.env` must have
`VITE_API_BASE_URL=http://localhost:8000/api`.

## Demo logins (password for all: `demo123`)

| Role | Email |
|---|---|
| Biochar Company | company@agromaya.in |
| Gram Panchayat | panchayat@agromaya.in |
| Farmer | farmer@agromaya.in |

Or create your own account on the Register page.

## Reset the database
Stop the server, delete `agromaya.db`, start again (or `python -m app.seed --reset`).

## Switch to PostgreSQL
`pip install psycopg2-binary`, then in `.env`:
`DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/agromaya`
Tables are created automatically on start.

## Structure
```
app/
  main.py          app + CORS + startup
  config.py        reads .env
  database.py      engine / session
  models.py        tables
  schemas.py       request validation
  auth.py          bcrypt passwords, JWT tokens, role guards
  serializers.py   DB rows -> JSON shapes the React app expects
  seed.py          demo data
  routers/         auth, farmer, company, panchayat
```

## How the business flow works
1. Farmer lists residue -> status `Available`.
2. Company requests pickup -> `Pickup Scheduled`, and a `Pending` payment is created for the farmer.
3. Company marks collected -> `Collected`, and the payment becomes `Paid`.

Note: the monthly charts on the company/panchayat dashboards read the `monthly_stats` table (seeded sample numbers).
Everything else (listings, farmers, payments, batches, alerts) is live data.
