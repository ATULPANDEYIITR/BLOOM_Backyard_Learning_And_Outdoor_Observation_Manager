# Security Policy

## Supported development baseline

Security issues affecting the current default branch or active development branch are in scope for review.

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting feature for this repository when available. Avoid opening a public issue containing exploit steps, credentials, personal data or other sensitive details.

## Scope notes

The current implementation is a framework-neutral Python library with in-memory storage. It does not yet provide authentication, authorization, network endpoints, durable storage or media uploads. Do not expose it directly to untrusted network traffic as a production service.
