# Linear data import and migration plan

This document captures the current approach for bringing external work into the LobKing Linear workspace.

## Current state

- Linear workspace: **LobKing**
- Team: **LOB**
- No external tracker import has been committed or automated in this repo yet.
- The current source of truth for active operational work is the Linear workspace itself.

## Recommended migration flow

### 1. Explore / evaluate

Use Linear's evaluation materials first when migration scope is still unclear:

- Pitch guide: https://linear.app/switch/pitch-guide
- Pilot guide: https://linear.app/switch/pilot-guide

### 2. Migrate when ready

Follow Linear's migration guide for a full import rollout:

- Migration guide: https://linear.app/switch/migration-guide

## What to import

When importing from another tool, preserve at least:

- project / issue title
- description and acceptance criteria
- status / workflow stage
- priority
- assignee / owner
- labels / categories
- links to source systems

## Guardrails

- Do not commit export archives, CSVs, or API tokens to git.
- Keep one-off import files local or in a secure secret-managed location.
- Record the migration decision and source system in Linear comments or a follow-up repo note.

## Suggested follow-up work

If real migration work is needed later, create a follow-up issue covering:

- source tool(s) to import from
- fields to preserve
- import method (CSV, API, or native importer)
- dry-run validation plan
- cutover / rollback plan
