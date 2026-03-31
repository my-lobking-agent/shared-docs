# Linear integrations for LobKing

This document records the integration strategy for making Linear the operational source of truth for LobKing.

## Priority integrations

### GitHub

GitHub is the highest-value integration for this workspace because it connects issues to:

- pull requests
- commits
- branch activity
- delivery status

This is already aligned with the current workflow, where Linear issues move through PR-oriented states such as:

- In Progress
- In Review
- PR Submitted
- Done / Merged

### Agents

Agent-based work is a core part of the LobKing workflow.

Current setup already uses:

- OpenClaw agents
- orchestrator-driven issue execution
- PR-linked delivery back into Linear

That means the important practical integration pattern is:

- issue selected in Linear
- agent performs work in the repo
- PR URL posted back to Linear
- issue advanced through the workflow

### Slack

Slack is useful later if conversational issue creation or thread syncing becomes important, but it is not currently the primary execution surface for LobKing.

## Custom integration surface

For anything beyond built-in integrations, use the Linear GraphQL API:

- Developer docs: https://linear.app/developers

Use cases for custom automation here include:

- polling ready issues
- transitioning issue states
- posting status comments
- linking PR activity back to issues

## Recommended order of adoption

1. GitHub integration
2. Agent workflow integration
3. Slack or other communication-layer integrations
4. Additional imports / support / design integrations only when needed

## Guardrails

- Keep API keys and integration secrets out of git.
- Document integration behavior in the repo, but store credentials in secure runtime config only.
- Prefer integrations that reduce manual status updates and preserve a single source of truth in Linear.
