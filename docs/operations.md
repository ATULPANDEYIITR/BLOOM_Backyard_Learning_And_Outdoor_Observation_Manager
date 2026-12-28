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
- Data and audit events are lost when the process exits.
- JSON export is suitable for application-level data portability, not as a substitute for a database backup.

## Production path

1. Implement and test a durable SQLite adapter and schema migrations.
2. Add deployment configuration only after an HTTP application framework and application entry point are selected.
3. Introduce authentication, garden-level authorization and secrets management.
4. Containerize the actual application process, add health/readiness probes and run as a non-root user.
5. Configure HTTPS termination, persistent volumes, database backups, restore drills, structured logs and monitoring.
6. Add operational runbooks for database failure, restore, credential rotation, incident response and data deletion.

No Dockerfile, Kubernetes manifests, cloud deployment or production URL is claimed by this release because the repository does not yet contain a deployable web application or durable datastore.
