---
inclusion: always
---

# CodeScope — Engineering Standards and Conventions

This document is always included in context. Apply these standards to every code, design, and review decision for the CodeScope project.

## Project Identity

**CodeScope** is a production-grade AI-powered GitHub Pull Request Review Engine.
- Backend: Python 3.12, FastAPI (async), SQLAlchemy 2.0, Alembic, asyncpg
- Queue/Cache: Redis (Celery or ARQ workers)
- AI: LangGraph, OpenAI / Anthropic (structured outputs via Pydantic), pgvector for RAG
- Code Analysis: Tree-sitter for AST parsing
- Observability: OpenTelemetry, Prometheus, structured JSON logging
- Testing: Pytest + pytest-asyncio, httpx (async test client)
- Containerization: Docker + Docker Compose (target: not yet installed on this machine)
- Python package manager: uv (v0.13.6)

## Python Standards

- Python 3.12 (workspace-pinned via .python-version). Never write code targeting < 3.12.
- Use `async`/`await` throughout. Never use sync I/O in async paths.
- Type-annotate every function signature and class field. Use `from __future__ import annotations` for forward refs.
- Use Pydantic v2 models for all request/response schemas and config. Never use v1-style validators.
- Use SQLAlchemy 2.0 `AsyncSession` with `async with session.begin()` transaction blocks. Never use the 1.x Session API.
- Dependency injection via FastAPI `Depends()`. No global mutable state.

## Architecture Principles

- Clean Architecture: domain logic must not import from infrastructure (DB, HTTP, Redis). Use repository/service patterns.
- SOLID: single responsibility per module, open/closed for extension points (analyzers, review strategies), dependency inversion via interfaces.
- Idempotency: every webhook handler and background job must be idempotent. Use deduplication keys stored in Redis.
- Fail safe: validate GitHub webhook signatures before processing any payload. Reject unsigned requests with 403.
- Secrets in environment variables only. Never hardcode credentials. Use `pydantic-settings` for config management.

## API Design

- All endpoints under versioned prefix: `/api/v1/`.
- Consistent JSON error envelope: `{"error": {"code": str, "message": str, "details": ...}}`.
- Use HTTP 202 Accepted for async job dispatch (webhook receipt, review trigger).
- Document every endpoint with OpenAPI descriptions and response models.

## Background Jobs

- Webhook receipt → enqueue job → return 202. Never process inline.
- Each job carries a `job_id` (UUID) used for idempotency and tracing.
- Retry with exponential backoff + jitter. Max 3 retries for LLM calls.
- Dead-letter queue for permanently failed jobs.

## Testing

- Unit tests for all domain logic (pure functions, no DB/network).
- Integration tests use real async DB (SQLite in-memory or test Postgres) + Redis (fakeredis).
- 100% coverage target on domain layer, ≥80% on API layer.
- Never use `time.sleep()` in tests. Use async mocks or event-driven assertions.

## Observability

- Structured JSON logs everywhere. Fields: `event`, `trace_id`, `span_id`, `job_id`, `pr_number`, `repo`, `duration_ms`, `level`.
- OpenTelemetry traces on every API request and background job.
- Prometheus metrics: request latency, job queue depth, LLM call latency, error rates.

## Security

- Validate GitHub webhook HMAC-SHA256 signature on every inbound payload.
- Never log raw PR content or code diffs — they may contain secrets.
- Rate-limit all public endpoints.
- Parameterized SQL only. Never string-format queries.
- Rotate secrets via environment — never in git history.

## Documentation Retrieval

Before writing any code involving a library, resolve and fetch current documentation via Context7 MCP. This applies to: FastAPI, SQLAlchemy, Pydantic, Redis, LangGraph, Tree-sitter, asyncpg, Alembic, Celery/ARQ, httpx, OpenTelemetry, Pytest.
