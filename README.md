# Notes App — Stack containerizado

Stack de ejemplo para Foro Clase 7. Tres servicios orquestados con Docker Compose.

## Servicios

| Servicio | Tecnología | Puerto |
|---|---|---|
| frontend | nginx:alpine + HTML/JS | 80 |
| backend | FastAPI + SQLAlchemy | interno |
| db | PostgreSQL 16 Alpine | interno |

## Levantar el stack

```bash
cp .env.example .env
docker compose up --build
```

La app queda disponible en http://localhost

## Correr los tests

Con el stack levantado:

```bash
pip install -r tests/requirements-test.txt
pytest tests/ -v
```

## Estructura

```
.
├── docker-compose.yml
├── .env.example
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── main.py
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── index.html
└── tests/
    ├── requirements-test.txt
    └── test_api.py
```
