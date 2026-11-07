# Testing

Backend (pytest, inside the container, against `mizan_test`):

```powershell
docker compose exec mizan-backend pytest -v
```

Frontend (Vitest, type check, lint):

```powershell
docker compose exec mizan-frontend npm run test
docker compose exec mizan-frontend npm run build
docker compose exec mizan-frontend npm run lint
```

Manual end-to-end checks:

1. Open http://localhost:5180. The backend card shows healthy and the database ok.
2. The dashboard lists 2 profiles, 4 models and 6 engines, all planned.
3. `docker compose stop mizan-db`, then refresh: degraded, while profiles and models still load.
4. `docker compose stop mizan-backend`, then refresh: error messages with Retry.

Guard tests fail if anything is marked implemented or available. Update them deliberately when real functionality ships.