# Project ROSETTA

[![Tests](https://github.com/vxelm/rosetta-project/actions/workflows/tests.yml/badge.svg)](https://github.com/vxelm/rosetta-project/actions/workflows/tests.yml)

A data pipeline that turns GPS and passenger telemetry from an informal transit fleet into operational and financial visibility — simulated end-to-end: Python event simulator → PostgreSQL/PostGIS → live Streamlit dashboard.

## The problem

Collective transit ("combis" in metropolitan Mexico City) operates with no telemetry. Operators don't know where their units are in real time, how many passengers each one carries, or how much revenue a shift actually produces — fares are cash, and the only report is the driver's word. ROSETTA models that fleet and builds the missing layer: position tracking, route compliance, and an auditable passenger event log.

![Dashboard](assets/dashboard.gif)

## What it does

- **Live fleet map** — latest position, heading, and available seats per unit, resolved with a `ROW_NUMBER() OVER (PARTITION BY id_combi ORDER BY timestamp DESC)` query over the telemetry stream ([src/dashboard.py](src/dashboard.py)).
- **Route deviation detection** — geofencing with `ST_Within` against each route's PostGIS polygon; off-route points are persisted to a `deviations` table and surfaced as a daily KPI ([src/etl.py](src/etl.py)).
- **Daily revenue estimate** — passenger deltas per unit computed with `LAG()` over telemetry, multiplied by the flat fare; auditable against the driver's cash report.
- **Waiting passengers on the map** — simulated riders spawn from a calibrated demand curve, wait at real route waypoints, board and alight; clicking one shows origin, destination, and time waited.
- **Per-unit drill-down** — clicking a combi shows real boardings (counted from `passenger_events`, not from instantaneous seat counts), revenue, and hours worked today.
- **Active-fleet KPI** — units that emitted telemetry in the last 5 minutes.

## Architecture

```mermaid
flowchart LR
    subgraph SIM["Simulator — Python"]
        D["Demand model D(t)<br/>3 Gaussians + Poisson arrivals"]
        P["Passenger actors<br/>WAITING → ON_BOARD → ARRIVED"]
        C["Combi actors<br/>route traversal + GPS noise"]
        D --> P
        P <-->|"board / alight"| C
    end
    subgraph DB["PostgreSQL 16 + PostGIS"]
        CAT[("catalog<br/>combi · route POLYGON · workday")]
        T[("telemetry<br/>POINT, every 3 s")]
        E[("passenger_events<br/>append-only log")]
        DEV[("deviations")]
    end
    C -->|"snapshots"| T
    P -->|"state-change events"| E
    ETL["Geofencing ETL<br/>ST_Within + anti-join"]
    T --> ETL
    ETL --> DEV
    subgraph DASH["Streamlit dashboard"]
        M["Live map — pydeck"]
        K["KPIs · revenue · drill-down"]
    end
    T --> M
    E --> K
    DEV --> K
```

## Design highlights

**Event sourcing for the passenger lifecycle.** Passengers are stored as an immutable catalog (`Passengers`) plus an append-only state log (`PassengerEvent` in [models/schemas.py](models/schemas.py)) — a row is written only when something happens (spawn, board, alight), not per tick. This cuts write volume from ~360k rows/hour to ~900 while keeping every derived metric reconstructible from timestamps: wait time, trip duration, origin–destination pairs. On process restart, in-memory state is rebuilt by replaying the log (`load_waiting_passengers` in [src/main.py](src/main.py)).

**Producers emit plain dicts, not ORM objects.** The orchestrator hands `persist_passenger_events` a `list[dict]`; ORM construction happens only inside the sink ([src/main.py](src/main.py)). Serializable events and a single storage boundary mean the Postgres sink can be swapped for a queue (Kafka/Kinesis) without touching the simulation loop.

**Idempotent deviation detection via anti-join.** The geofencing ETL selects telemetry points where `NOT ST_Within(location, route.polygon)`, anti-joined against already-recorded deviations (`LEFT JOIN deviations … WHERE deviations.id IS NULL` in [src/etl.py](src/etl.py)). The job can re-run at any time without producing duplicates — no state file, no high-water mark.

**Calibrated demand model.** Passenger arrivals follow D(t), a sum of three Gaussians fit to observed ridership patterns (R² = 0.97 — see doc 08), evaluated at the current hour and scaled into a Poisson arrival rate per tick ([src/demand.py](src/demand.py), `spawn_passengers` in [src/main.py](src/main.py)). Morning and evening peaks emerge from the fit, not from hardcoded schedules.

**Shared enum kernel to break import cycles.** `PassengerState` and `CombiState` live in [models/enums.py](models/enums.py), a module with zero heavy dependencies, imported by both the simulator (business logic) and the SQLModel schemas (persistence). Both layers depend on a stable definition instead of on each other.

## Tech stack

Python 3.12 · PostgreSQL 16 + PostGIS · SQLModel · Shapely · Streamlit · Pydeck · Docker · uv

## Getting started

Requirements: Python 3.12+, Docker, [`uv`](https://docs.astral.sh/uv/).

```bash
git clone <repo-url>
cd rosetta-project
uv sync
```

Create a `.env` file at the project root:

```env
POSTGRES_USER=rosetta
POSTGRES_PASSWORD=your_password
POSTGRES_DB=rosetta_db
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

Then, in order (the fleet catalog must exist before the simulator logs its workday):

```bash
docker compose up -d                  # 1. PostgreSQL + PostGIS
uv run python -m scripts.init_db      # 2. Create schema
uv run python -m scripts.seed_db      # 3. Seed fleet and route
uv run python -m src.main             # 4. Simulator — 10 units emitting every 3 s
uv run streamlit run src/dashboard.py # 5. Dashboard at http://localhost:8501
```

## Documentation

Full technical docs (in Spanish) live in [docs/Rosetta-project/](docs/Rosetta-project/). Most relevant:

- [00. Bitácora del Proyecto](docs/Rosetta-project/00.%20Bitacora%20del%20Proyecto.md) — phase-by-phase design decisions and their rationale
- [04. Datos Inmutables vs Volátiles por señal](docs/Rosetta-project/04.%20Datos%20Inmutables%20vs%20Volatiles%20por%20señal.md) — the data contract per signal
- [08. Reporte — Calibración de Demanda](docs/Rosetta-project/08.%20Reporte%20—%20Calibración%20de%20Demanda.md) — how D(t) was fit and validated
