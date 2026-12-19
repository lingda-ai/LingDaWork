# ADR 004 — Tenant-Ready Core and Extension Hooks

**Status:** Accepted
**Date:** 2026-12
**Supersedes:** none
**Related:** ADR 001 (single-process model)

---

## Context

The community edition is single-tenant and single-process. The commercial
edition needs multi-tenancy, SAML/SCIM, resource ACLs, a tamper-evident audit
log, quotas, and a worker/queue deployment. Forking the core or adding
`if enterprise` branches would create two schemas and two products.

Octop already provides a server extension entry point
(`lingdawork.extensions`, see `docs/extensions.md`). The missing pieces are a
tenant context and generic hook points that the enterprise package can replace.

## Decision

1. Keep one core codebase. The enterprise edition is a separate wheel
   (`lingdawork-enterprise`) that depends on `lingdawork` and registers a
   `register_hooks(registry)` entry point.
2. Add `tenant_id TEXT NOT NULL DEFAULT 'default'` to tenant-owned tables now.
   The community edition always runs as `default`; behavior is unchanged.
3. Add three seams in the core:
   - `infra/tenancy.py`: `TenantContext`, context variable, default resolver.
   - `infra/policy.py`: `Authorizer` protocol and a community implementation.
   - `infra/audit.py`: `AuditEvent` and a database-backed default sink.
4. Expose them through `ExtensionRegistry`; every hook has a community-safe
   default. Core code calls the hook, never the edition.
5. The community build must not contain enterprise code. Feature flags are for
   UX only and are not a license or security boundary.
6. Enterprise tables use the `ee_` prefix and an independent migration
   namespace. The enterprise package must not `ALTER` core tables; if a core
   column is needed, it lands in core as a generic, nullable capability.

## Consequences

- A fresh database runs migration 029 and gets tenant columns and indexes; an
  existing database is backfilled with `default` by an idempotent helper.
- Repositories can start filtering by `current_tenant_id()` incrementally. The
  audit repository is the first one; other repositories keep their existing
  ownership checks until each is migrated and tested.
- The enterprise package only adds management tables (`tenant`, `department`,
  `tenant_member`, `role`, `resource_acl`, `ee_*`) and replaces hooks.
- The community runtime remains single-process. HA (queue + worker) is an
  enterprise deployment mode implemented behind the same interfaces.
- Upstream merges stay tractable: the core diff is limited to generic columns
  and hooks, not edition-specific branches.

## Alternatives considered

| Alternative | Why rejected |
|-------------|--------------|
| Fork the core for enterprise | Two schemas, two migration paths, permanent merge debt |
| Single public repo with `ee/` | Enterprise source, license checks, and pricing logic become public |
| Runtime feature flags only | Code is present and can be patched; not a commercial boundary |
| Separate schema per edition | Community data cannot be upgraded in place; restores break |

## Follow-ups

- Migrate repositories to tenant-scoped queries module by module, each with a
  cross-tenant denial test.
- Add `tenant_id` to auth/config tables only after their uniqueness constraints
  are redesigned (for example `settings(tenant_id, key)`).
- Enterprise package owns its own schema-version table and runs its migrations
  after the core migration under the same startup lock.
