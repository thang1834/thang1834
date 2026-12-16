# Migrating 287 Routes from Python to Rust Without Downtime

A production land-document system (OCR, parcel maps, form generation) ran on
Python. Over several months I migrated its HTTP surface — 287 routes — to
Rust (Axum + Tokio + sqlx + PostgreSQL), route by route, while the system
stayed live for daily work.

## Approach

- **Strangler pattern:** a gateway routes each endpoint to Python or Rust;
  routes flip individually after parity is proven, never in a big bang.
- **Parity before cutover:** read routes run in comparison mode — both
  implementations answer, responses are diffed on real data, and the route
  only switches when diffs reach zero.
- **Frozen migrations:** sqlx migrations 0001–0007 are immutable; schema
  changes only ever append. Both stacks share one PostgreSQL database.
- **CI discipline:** fast CI scoped by changed area on every PR, a full
  test suite (5,100+ tests) before every deploy, single self-hosted runner.

## Lessons

- Header-level parity matters: a missing `Cache-Control: no-store` on one
  JSON path failed the full suite — diffing bodies is not enough.
- Race semantics differ by stack: a duplicate-code update returned 200 in
  Python and 409 in Rust; Rust was right, Python got fixed.
- Keep one route in Python when the cost/benefit says so. 286/287 converted
  is a decision, not an unfinished job.
