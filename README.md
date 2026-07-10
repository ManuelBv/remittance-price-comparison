# Remittance Price Comparison Tool

An ad-hoc, internal webpage for comparing Remitly's price against competitors
(Wise, WorldRemit, Xoom) for a given send corridor and amount. You pick a
"from" country, a "to" country, and an amount; the tool live-queries all four
providers and shows a table ranked by **true cost to the recipient** —
send amount converted at the mid-market rate, minus what the recipient
actually receives. That number reveals hidden fx markup that a "$0 fee"
provider can bury in the exchange rate instead of the fee.

See [PLAN.md](PLAN.md) for the full set of scoping decisions (corridor
matrix, competitor list, failure-handling policy, etc.) and what's
deliberately out of scope for this phase.

## Status

- **Wise**: real integration, hits Wise's public quote API live.
- **Remitly, WorldRemit, Xoom**: stubbed. Their pricing calculators are
  JS-rendered pages with no documented public API, and finding their real
  quote endpoints requires a browser DevTools session (Network tab) that
  wasn't available while building this. The stubs return plausible
  synthetic quotes behind the same interface as Wise, so the rest of the
  pipeline (ranking, API, frontend) is fully working and provable — swap in
  a real integration per provider once the endpoint is known (see
  `backend/app/providers/wise.py` for the pattern to follow).
- Failure mode is **strict all-or-nothing**: if any one of the four
  providers fails, the whole comparison request fails with a network error
  message rather than showing a partial table.
- Postgres is wired into the stack (schema migrated) but nothing is written
  to it yet — query history is a later phase, not built now.

## Stack

- **Backend**: Python, [uv](https://docs.astral.sh/uv/), FastAPI, SQLAlchemy
  + Alembic, Postgres. Typed (mypy strict), linted (ruff), tested (pytest).
- **Frontend**: React + TypeScript, Vite, ESLint, Vitest + Testing Library.
- **Infra**: Docker Compose (backend, frontend, Postgres), all local.

## Running it

### Option A — Docker Compose (recommended, matches production-like setup)

From `apps/remitly/`:

```bash
docker compose up --build
```

This starts:

- Postgres on `localhost:5432` (runs migrations automatically on backend startup)
- Backend API on `http://localhost:8000`
- Frontend on `http://localhost:5173`

Open `http://localhost:5173` in a browser, pick a corridor and amount, and
hit Compare.

Stop everything with `docker compose down` (add `-v` to also drop the
Postgres volume).

### Option B — Running backend and frontend directly

**Backend** (`apps/remitly/backend/`):

```bash
uv sync
uv run uvicorn app.main:app --reload
```

The backend calls Wise's public API and a free public fx-rate API directly —
no local Postgres is required for it to serve `/compare` (Postgres is only
needed if you also want migrations applied; see below).

To run migrations against a local Postgres:

```bash
DATABASE_URL=postgresql+psycopg://remitly:remitly@localhost:5432/remitly uv run alembic upgrade head
```

**Frontend** (`apps/remitly/frontend/`):

```bash
npm install
npm run dev
```

By default the frontend calls the backend at `http://localhost:8000`;
override with a `VITE_API_BASE_URL` env var if needed.

## Testing

**Backend**:

```bash
cd backend
uv run pytest        # tests
uv run mypy app       # type check
uv run ruff check .   # lint
```

**Frontend**:

```bash
cd frontend
npm test              # vitest, single run
npm run lint           # eslint
npx tsc -b             # type check
```

## Supported corridors

Send from: USA, UK, Canada, Romania
Receive in: USA, UK, Canada, Romania, Mexico, India

Mexico and India are receive-only in this tool (they're not offered as
"from" countries), matching the brief's note that most countries only
receive, not send.
