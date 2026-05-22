# UpPet API

Backend FastAPI para o SaaS UpPet.

## Stack

- FastAPI
- PostgreSQL/Supabase
- SQLAlchemy 2
- Alembic
- JWT
- Pytest
- Ruff

## Rodando Local

```bash
cp .env.example .env
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
docker compose up -d postgres
alembic upgrade head
python scripts/seed_permissions.py
fastapi dev app/main.py
```

API:

```txt
http://localhost:8000
```

Docs:

```txt
http://localhost:8000/docs
```

## Arquitetura

```txt
app/
  core/       configuracao, seguranca e permissoes
  db/         sessao, base e modelos compartilhados
  common/     dependencias, erros e paginacao
  modules/    dominios do SaaS
```

Cada modulo segue:

```txt
router.py
service.py
schemas.py
models.py
repository.py
```
