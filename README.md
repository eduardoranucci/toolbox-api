# FastAPI Template

Template de projeto FastAPI com estrutura organizada por domínio, pronto para produção.

## Stack

| Tecnologia | Uso |
|---|---|
| **FastAPI** | Framework web |
| **SQLAlchemy 2.0 (async)** | ORM |
| **aiomysql** | Driver MySQL async |
| **Alembic** | Migrations de banco |
| **SlowAPI** | Rate limiting por IP |
| **pydantic-settings** | Configuração via `.env` |
| **CORS** | Middleware nativo configurável |
| **Ruff** | Linting e formatação |
| **uv** | Gerenciador de pacotes e dependências |

## Estrutura

```text
src/
├── core/
│   ├── config.py          # Settings (pydantic-settings, CORS, logs, DB)
│   ├── context.py         # ContextVar para correlation ID
│   ├── database.py        # AsyncEngine, SessionLocal, Base, get_db
│   ├── exceptions.py      # Handlers globais (429, 500)
│   ├── limiter.py         # Instância global do SlowAPI
│   └── logging.py         # JSON formatter + setup_logging
├── middleware/
│   └── correlation_id.py  # Middleware X-Request-ID
├── domains/
│   └── example/           # Domínio de exemplo (padrão a seguir)
│       ├── models.py      # SQLAlchemy ORM model
│       ├── schemas.py     # Pydantic schemas (request/response)
│       ├── repository.py  # Acesso ao banco
│       ├── service.py     # Regras de negócio
│       └── router.py      # APIRouter + rate limit por rota
└── main.py                # App FastAPI + middlewares (CORS, CorrelationId) + lifespan
```

## Setup

### 1. Configurar variáveis de ambiente

Copie o arquivo de exemplo e edite com suas configurações:

```bash
cp .env.example .env
```
No arquivo `.env`, você pode configurar variáveis como credenciais do banco (`DATABASE_URL`), nível de log, feature flags e as origens permitidas da API (`CORS_ORIGINS`).

### 2. Instalar dependências

O projeto utiliza o moderno e rápido gerenciador de pacotes `uv`. Para sincronizar o ambiente virtual:

```bash
uv sync
```

### 3. Rodar migrations

```bash
# Gerar uma migration (após criar/alterar models)
alembic revision --autogenerate -m "descrição"

# Aplicar migrations pendentes
alembic upgrade head
```

### 4. Iniciar o servidor

```bash
fastapi dev src/main.py
```

A API ficará disponível em `http://localhost:8000`.
Docs interativas disponíveis em: `http://localhost:8000/docs`.

## Rotas disponíveis

| Método | Rota | Descrição | Rate limit |
|---|---|---|---|
| `GET` | `/health` | Health check (status do app e DB) | — |
| `GET` | `/api/items/` | Lista todos os items | 50/min |
| `GET` | `/api/items/{id}` | Busca item por ID | 50/min |
| `POST` | `/api/items/` | Cria um novo item | 20/min |

## Padrão para novos domínios

Para adicionar um novo domínio (ex: `orders`):

1. Crie a pasta `src/domains/orders/` contendo: `models.py`, `schemas.py`, `repository.py`, `service.py`, e `router.py`.
2. Importe o seu model em `migrations/env.py` para que o Alembic consiga detectá-lo.
3. Registre o router em `src/main.py`:
   ```python
   from src.domains.orders.router import router as orders_router
   app.include_router(orders_router, prefix="/api")
   ```
4. Gere a migration: `alembic revision --autogenerate -m "add orders table"`

## Linting e Formatação

O projeto utiliza o `Ruff` para análise estática de código (linting) e formatação.

```bash
# Verificar código (lint)
uv run ruff check src/

# Corrigir automaticamente problemas identificados pelo lint
uv run ruff check --fix src/

# Formatar o código
uv run ruff format src/
```

## Logs

Todos os logs emitidos no console são em formato JSON (padronizado no `setup_logging`) contendo:
- `timestamp`, `level`, `logger`, `message`
- `correlation_id` — rastreável através do header `X-Request-ID`

Exemplo de saída:
```json
{"timestamp": "2025-01-01T12:00:00+00:00", "level": "INFO", "logger": "uvicorn.access", "message": "...", "correlation_id": "a1b2c3d4-..."}
```