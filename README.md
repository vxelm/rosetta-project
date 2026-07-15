# Project ROSETTA

Sistema **end-to-end** de ingeniería de datos y telemetría en tiempo real para movilidad urbana. Simula una flota de combis que emite telemetría GPS y eventos de pasajeros, la procesa con PostgreSQL + PostGIS (geofencing), audita los ingresos de la operación y la visualiza en un dashboard en vivo. Traduce el caos del transporte público en inteligencia de negocio procesable.

---

## Requisitos

- Python 3.12+
- Docker Desktop
- [`uv`](https://docs.astral.sh/uv/) (`pip install uv`)

---

## Instalación

```bash
git clone <repo-url>
cd rosetta-project
uv sync
```

Crea un archivo `.env` en la raíz del proyecto con las credenciales de la base de datos:

```env
POSTGRES_USER=rosetta
POSTGRES_PASSWORD=tu_password
POSTGRES_DB=rosetta_db
```

---

## Uso

**1. Levantar la base de datos**

```bash
docker compose up -d
```

**2. Inicializar el esquema**

```bash
uv run python -m scripts.init_db
```

**3. Cargar los datos iniciales** (flota y ruta)

```bash
uv run python -m scripts.seed_db
```

**4. Ejecutar el simulador**

```bash
uv run python -m src.main
```

El simulador correrá indefinidamente, emitiendo telemetría de 10 combis cada 3 segundos hacia PostgreSQL. Déjalo corriendo en una terminal aparte.

**5. Abrir el dashboard** (Centro de Comando)

```bash
uv run streamlit run src/dashboard.py
```

Abre `http://localhost:8501` en el navegador: mapa en vivo de la flota, KPIs financieros y detección de desvíos de ruta.

---

## Documentación

La documentación técnica completa está en [`docs/Rosetta-project/`](docs/Rosetta-project/):

- `00. Bitacora del Proyecto.md` — decisiones de diseño y estado de avance
- `01 Project ROSETTA.md` — visión general y arquitectura
- `02. Product Requirements Document (PRD).md` — alcance y criterios de éxito
- `03. Estructura de proyecto.md` — organización de carpetas y módulos
- `04. Datos Inmutables vs Volatiles por señal.md` — contrato de datos por señal
- `05. Mejoras Pendientes.md` — deuda técnica y refactors pendientes
- `06. Advertencias de Code Review.md` — hallazgos de code review
- `07. API Reference - Simulador.md` — referencia de la API del simulador
- `08. Reporte — Calibración de Demanda.md` — calibración del modelo de demanda D(t)
- `09. Diseño — Despacho de Combis por Demanda.md` — diseño de la Fase 8 (base + despachador)
- `10. Conceptos a Estudiar — Entrevista DE.md` — conceptos de entrevista anclados al proyecto
