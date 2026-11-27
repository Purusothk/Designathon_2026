# PostgreSQL database configuration (no Docker)

## Option A — PostgreSQL installed locally

1. Install PostgreSQL 15 or 16 and pgAdmin 4.
2. During installation, remember the postgres administrator password and port (normally 5432).
3. Open pgAdmin, connect to your local server, then open Query Tool.
4. Run:

```sql
CREATE USER claims_user WITH PASSWORD 'StrongPassword';
CREATE DATABASE cashless_claims OWNER claims_user;
GRANT ALL PRIVILEGES ON DATABASE cashless_claims TO claims_user;
```

5. Open `.env` in the project root and set:

```env
DATABASE_URL=postgresql+psycopg://claims_user:StrongPassword@localhost:5432/cashless_claims
```

Replace `StrongPassword` with the password you used. URL-encode special characters in passwords.

Tables are created automatically by the FastAPI application at startup. The demo records are seeded automatically if the claims table is empty.

## Option B — Existing PostgreSQL server

Use the hostname/IP, port, database name, username and password supplied by your DBA:

```env
DATABASE_URL=postgresql+psycopg://USERNAME:PASSWORD@HOST:5432/DATABASE_NAME
```

Ensure inbound TCP 5432 is permitted from the machine running the backend, and that PostgreSQL `listen_addresses` and `pg_hba.conf` permit the connection. Do not expose PostgreSQL publicly.

## Where is the DB connection configured?

- Project root `.env`: actual connection string.
- `backend/app/core/config.py`: loads `DATABASE_URL`.
- `backend/app/db.py`: creates SQLAlchemy engine and sessions.
- `backend/app/main.py`: creates tables on startup.
- `backend/app/models.py`: table definitions.

The frontend never connects directly to PostgreSQL. It calls FastAPI endpoints; only the backend connects to the database.
