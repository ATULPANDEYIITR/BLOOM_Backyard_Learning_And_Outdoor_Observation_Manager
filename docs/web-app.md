# BLOOM interactive garden studio

The `web/` directory contains a dependency-free browser interface for exploring the BLOOM garden workflows. It is intentionally separate from the Python package and can be opened directly in a modern browser.

## Run locally

From the repository root:

- Open `web/index.html` in a browser, or
- Run `python -m http.server 8080` and visit `http://localhost:8080/web/`.

No Node.js build, package installation or external API key is required. Google Fonts are an optional visual enhancement; the interface has system-font fallbacks.

## Included interactions

- Search plants by name or species and filter by recorded health state.
- Add plants with a name, optional species and visual colour.
- Log a dated observation with optional height and leaf count, a recorded health state and notes.
- Update plant cards and the height journal when an observation is saved.
- Complete care checklist items and add a new task.
- Review the five most recent field notes in the observation activity feed.
- Export the current browser workspace as a versioned JSON backup or download observation history as CSV.
- Retain browser demo data in local storage between visits.

The first visit loads illustrative sample data. Data is local to the browser profile and is not synchronized with the Python repository, SQLite database, another device or another user. Clearing browser storage removes this local workspace. Use the export action to create a portable copy.

## User experience and accessibility

The layout adapts to narrow screens, uses semantic headings and labels, exposes live updates through status regions, supports keyboard-operable native form controls and honours reduced-motion preferences. Plant health labels describe user-recorded states; the UI does not diagnose plant disease or prescribe treatment.

## Current boundary

This is a static frontend prototype, not a deployed multi-user application. It does not yet call the Python API, authenticate users, upload photographs, fetch weather or synchronize records. Do not enter confidential or sensitive information. A future integration should add a versioned HTTP API, server-side validation, authentication, authorization, CSRF protection where cookie sessions are used, and explicit data migration and backup policies.
