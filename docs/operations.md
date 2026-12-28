# Operations guide

## Current development execution

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Current runtime characteristics

- The library is framework-neutral; no web process or listening port is started.
- `GardenService()` creates an isolated in-memory repository unless one is injected.
- For durable local persistence, initialize `SQLiteGardenRepository("data/bloom.sqlite3")` and inject it into `GardenService`.
- Close the repository during application shutdown. Protect the database and its WAL/SHM files with OS permissions, and perform consistent backups with restore testing.
- The SQLite adapter targets local/single-node use; it does not replace a managed database for multi-instance deployments.
- JSON export is suitable for application-level data portability, not as a substitute for a database backup.

## Production path

1. Add a PostgreSQL adapter and migration tooling when multi-instance deployment is required.
2. Make domain writes and audit writes atomic and add retention, backup and restore testing.
3. Add deployment configuration only after an HTTP application framework and application entry point are selected.
4. Introduce authentication, garden-level authorization and secrets management.
5. Containerize the actual application process, add health/readiness probes and run as a non-root user.
6. Configure HTTPS termination, persistent volumes, database backups, restore drills, structured logs and monitoring.
7. Add operational runbooks for database failure, restore, credential rotation, incident response and data deletion.

No Dockerfile, Kubernetes manifests, cloud deployment or production URL is claimed by this release because the repository does not yet contain a deployable web application or production deployment stack.
