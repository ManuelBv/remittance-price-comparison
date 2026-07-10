# Remittance Price Comparison Tool — Plan

## Purpose

Ad-hoc, non-technical, on-demand webpage: user picks a send country, a receive
country, and an amount; the tool live-queries Remitly and three competitors,
computes true cost-to-recipient for each, and displays a ranked table.

This is a competitive analysis tool for Remitly — "where do we rank on price
for this corridor, right now."

## Locked decisions (from requirements review)

1. **Ranking metric**: rank by **total cost to recipient**, not advertised fee.
   For a given send amount, cost = (send amount × mid-market fx rate) −
   (actual amount recipient receives, per provider's quote). This captures fx
   markup that a "$0 fee" provider can hide in the exchange rate.

2. **Data sourcing**: reverse-engineer each competitor's internal
   pricing/quote endpoint (the JSON/XHR call their own web calculator makes).
   **Known fragility**: these are undocumented, can change or break without
   notice, and this approach sits in a ToS gray area — acceptable for an
   internal ad-hoc tool, not something to ship externally as-is.

3. **Corridors** (send × receive, minus self-pairs):
   - SEND: USA, UK, Canada, Romania
   - RECEIVE: USA, UK, Mexico, India, Romania, Canada
   - 20 possible corridors. Not pre-validated against real provider coverage —
     if a provider doesn't support a corridor, that surfaces as a live
     failure at query time, not a hardcoded rule.

4. **Competitors**: Remitly, Wise, WorldRemit, Xoom (4 total).

5. **Interaction model**: single form (from / to / amount) → submit →
   live-query all 4 providers for that one corridor/amount → ranked table.
   Not a precomputed full matrix, not a default/fixed amount — user-entered
   amount matters because provider fee structures are tiered by amount.

6. **Infra (P0)**:
   - Docker Compose: backend (Python/FastAPI), frontend, Postgres.
   - Postgres is provisioned and migrated **now** (schema exists) but
     **unwritten** in P0 — no query logging yet. This is deliberate: avoids
     re-plumbing the stack later, but P0 stays stateless in behavior.
   - History / persistence of past queries is **P2**, out of scope until the
     rest works.

7. **FX benchmark**: mid-market rate comes from an **independent free public
   fx API** (e.g. exchangerate.host / open.er-api.com), never derived from
   any competitor's own quote — needed as a neutral baseline to reveal each
   provider's hidden fx margin.

8. **Failure mode**: **strict all-or-nothing**. If any of the 4 providers
   fails to return a quote for the chosen corridor/amount, the whole request
   fails and the UI shows a network/error message — no partial table. This
   is intentional (a partial ranking was judged more misleading than useful
   for competitive analysis), even though it means one flaky undocumented
   endpoint can block the whole comparison. Accepted tradeoff.

## Out of scope for P0

- Query history / storage reads or writes.
- Mobile UI (desktop table only).
- Any country outside the 6 listed.
- Any competitor beyond the 4 listed.
- Caching of provider responses.
- Auth / multi-user concerns (internal ad-hoc tool).

## Open items to resolve during implementation (not yet asked)

- Exact internal endpoints for Remitly / WorldRemit / Xoom (Wise has a
  documented public API — least risk). Needs per-provider recon before
  writing each integration module.
- Whether provider quote responses need normalization for delivery
  method/speed display (brief calls out "delivery methods, times to deliver"
  as meta to show alongside price — not yet nailed down whether that's
  shown per-provider as extra columns or just price-ranked with meta as
  secondary info).
- Rate limiting / backoff behavior when hitting competitor endpoints
  repeatedly during dev.

## Proposed structure

```
apps/remitly/
  PLAN.md                 <- this file
  docker-compose.yml
  backend/
    app/
      main.py              FastAPI app, /compare endpoint
      providers/
        base.py             shared interface: quote(from, to, amount) -> Quote
        remitly.py
        wise.py
        worldremit.py
        xoom.py
      fx.py                 mid-market rate lookup
      ranking.py            cost-to-recipient calc + sort
      db/
        models.py            Postgres schema (unused writes in P0)
        migrations/
    requirements.txt
    Dockerfile
  frontend/
    (simple desktop table UI — framework TBD, likely plain React or
     server-rendered depending on what's fastest to stand up)
    Dockerfile
```

## Next steps

1. Recon each competitor's real pricing endpoint (manual browser devtools
   pass per provider) before writing integration code.
2. Stand up FastAPI skeleton + docker-compose (backend, frontend, postgres
   containers wired, Postgres schema migrated but unused).
3. Implement Wise integration first (documented API, lowest risk) to prove
   the pipeline end-to-end for one corridor.
4. Add Remitly, WorldRemit, Xoom integrations.
5. Build ranked table frontend.
6. Wire strict all-or-nothing error handling + network error message.
