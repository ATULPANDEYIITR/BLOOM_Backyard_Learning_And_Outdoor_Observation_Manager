# Security and data protection

## Implemented baseline

- Domain constructors reject invalid field types, oversized text, naive timestamps, invalid enumerations, negative measurements, and invalid watering intervals.
- Application services enforce garden-to-plant relationships and prevent writes to archived gardens.
- The generic record service uses defensive copies and reserves `id` and `created_at` for system metadata.
- The in-memory repository adapter returns defensive copies and synchronizes in-process operations.
- The SQLite adapter uses parameterized statements, database constraints, foreign keys and indexes; file database access still depends on operating-system permissions.
- GitHub Actions uses read-only repository permissions for CI and does not require application secrets.
- CI upgrades setuptools and filelock to versions at or above the fixed versions reported by the dependency audit.
- The project has no runtime third-party dependencies.

## CI dependency auditing

The build environment requires setuptools 84.1.0 or newer and filelock 4.3.0 or newer so the packaging and audit toolchain does not use versions with known advisories. CI runs `pip-audit --skip-editable`: this excludes only the repository's unpublished editable project from PyPI package matching while continuing to audit installed third-party distributions. This is not a vulnerability ignore list or a blanket audit disablement.

## Important limitations

- There is no authentication or authorization. The `actor` string is an audit label, not a verified identity.
- The in-memory audit stream can be modified or lost with the process and is not tamper-proof.
- SQLite records are durable but are not encrypted at rest by this application; protect database, WAL and shared-memory files with OS permissions and storage encryption where required.
- Domain changes and audit events are separate SQLite transactions, so a process failure between writes can leave a mutation without its corresponding audit event.
- JSON exports may contain user-entered notes and should be stored and shared as sensitive data.
- No image upload, malware scanning, object storage or retention controls are implemented.
- No web/API server is included, so network security controls are not yet applicable.

## Deployment requirements before production

1. Add PostgreSQL support and atomic domain/audit transaction handling when multi-instance operation is required; maintain tested SQLite backups.
2. Add an established authentication provider and server-side role and garden-membership authorization.
3. Keep secrets in a deployment secret manager; never store `.env` files or credentials in Git.
4. Apply request size limits, rate limiting, CSRF protections where relevant, secure cookies and CORS allow-lists in the eventual web layer.
5. Add structured log redaction, data retention and deletion workflows, and access logging.
6. Run dependency and static security checks in CI and review all proposed dependency updates.
7. Threat-model media uploads and any future weather, plant-identification or external integrations.

Report vulnerabilities through GitHub's private vulnerability reporting mechanism where it is enabled for the repository.
