# Project ROSETTA

Sistema de telemetría en tiempo real para la gestión de flotas de transporte público urbano. Simula una flota de combis emitiendo datos GPS y de pasajeros, detecta desvíos de ruta y audita los ingresos de la operación.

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
uv run python src/main.py
```

El simulador correrá indefinidamente, emitiendo telemetría de 10 combis cada 3 segundos hacia PostgreSQL.

---

## Documentación

La documentación técnica completa está en [`docs/Rosetta-project/`](docs/Rosetta-project/):

- `01 Project ROSETTA.md` — visión general y arquitectura
- `02. PRD.md` — alcance y criterios de éxito
- `00. Bitacora del Proyecto.md` — decisiones de diseño y estado de avance
