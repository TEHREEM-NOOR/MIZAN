# Database

PostgreSQL 16. Databases: `mizan` (development) and `mizan_test` (tests only).

Tables (migration `8c5424d5fdbb`): `linguistic_profiles`, `models`, `engine_capabilities`, plus `alembic_version`.

These tables are currently **unused**: the API serves profiles and models from Python data. Engines are not stored.

Commands:

```powershell
docker compose exec mizan-backend alembic revision --autogenerate -m "message"
docker compose exec mizan-backend alembic upgrade head
docker compose exec mizan-backend alembic downgrade base
```

Migrations are run manually. Never commit `.env`.