---
inclusion: always
---

# CodeScope — MCP Server Usage Guide

This guide tells the agent how to use each connected MCP server during CodeScope development.

## context7 (Documentation)

**When to use:** Before writing ANY code that calls a library API, or answering any question about a library's behavior, options, or defaults.

**Workflow:**
1. `resolve-library-id` with the library name and what you need.
2. `query-docs` with the resolved ID, one concept per call.

**Priority libraries for CodeScope:**
- FastAPI: routing, dependency injection, background tasks, middleware, lifespan
- SQLAlchemy 2.0: AsyncSession, mapped columns, relationship loading, async engine
- Pydantic v2: model validators, computed fields, model_config, settings
- Alembic: async migrations, autogenerate, downgrade safety
- LangGraph: StateGraph, nodes, edges, conditional routing, persistence
- Tree-sitter: Python bindings, grammar loading, node traversal, AST queries
- Redis-py: async client, pipeline, Lua scripts, pub/sub
- OpenTelemetry: tracer provider, span creation, context propagation
- Pytest + pytest-asyncio: async fixtures, event loop config, mock strategies
- httpx: async client, transport mocking for tests

## filesystem (Workspace Files)

**When to use:** Inspecting project structure, reading configuration files, verifying generated code, navigating the src tree.

**Restriction:** Only the CodeScope workspace root is accessible. Do not attempt paths outside `/Users/syedkhunmeer/Developer/CodeScope`.

## git (Repository Internals)

**When to use:**
- Inspecting commit history during git diff implementation.
- Validating branch state.
- Reviewing recent changes before making edits.
- Understanding git object model for the PR diff parsing feature.

**Repository:** `/Users/syedkhunmeer/Developer/CodeScope`

## github (GitHub API)

**When to use:**
- Fetching real PR data for testing the review engine.
- Inspecting webhook event payloads.
- Testing API calls against live GitHub data.
- Validating webhook configuration.

**Requires:** `GITHUB_PERSONAL_ACCESS_TOKEN` environment variable.
**Required scopes:** `repo`, `read:org`, `admin:repo_hook`

**Security:** Never log the token. Never embed it in code. Always read from env.

## postgres (Database — DISABLED)

**Activate when:** PostgreSQL dev container is running.
**How to activate:** Set `CODESCOPE_POSTGRES_URL=postgresql://user:pass@localhost:5432/codescope` and change `"disabled": false` in mcp.json.

**When to use once active:**
- Schema validation after Alembic migrations.
- Query plan analysis (`EXPLAIN ANALYZE`).
- Index effectiveness checks.
- Ad-hoc data inspection during development.

## redis (Cache/Queue — DISABLED)

**Activate when:** Redis dev container is running.
**How to activate:** Set `CODESCOPE_REDIS_URL=redis://localhost:6379` and change `"disabled": false` in mcp.json.

**When to use once active:**
- Inspect deduplication keys after webhook processing.
- Validate distributed lock state.
- Debug job queue depth and dead-letter contents.

## playwright (Browser/E2E Testing)

**When to use:**
- End-to-end API workflow verification.
- Simulating GitHub webhook delivery in integration tests.
- Testing any dashboard or web interface.
- Validating OpenAPI documentation renders correctly.
