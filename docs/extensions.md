# Server extensions

A product built on LingDaWork can ship as its own Python package that depends on the
`lingdawork` wheel, instead of a fork that patches LingDaWork's files. The package
declares one entry point in the `lingdawork.extensions` group:

```toml
[project.entry-points."lingdawork.extensions"]
my_product = "my_product.extension:extension"
```

The entry point resolves to any object. LingDaWork calls each of the hooks below
only if the object defines it.

| Hook | When | Use it to |
|------|------|-----------|
| `async on_startup(server)` | End of runtime boot (database, agents, gateway, cron are up) | Start background tasks, warm caches |
| `async on_shutdown(server)` | First step of `LingDaWorkServer.stop`, database still open | Stop background tasks |
| `configure_app(app, server)` | In `build_app`, before the dashboard catch-all route | `app.include_router(...)`, exception handlers, static mounts |
| `public_paths() -> PublicPaths` | First request | Name `/api/...` paths that skip the LingDaWork JWT (`exact`, `prefixes`) and that stay reachable before setup creates the first user (`setup_exact`, `setup_prefixes`) |
| `register_hooks(registry)` | First startup | Replace `tenant_resolver`, `authorizer`, `audit_sink`, `secret_provider`, `license_provider`, `quota_provider`, `migration_registry`, or `ui_manifest` |

```python
# my_product/extension.py
from fastapi import APIRouter
from lingdawork.infra.extensions import PublicPaths

router = APIRouter(prefix="/api/my-product")


class Extension:
    async def on_startup(self, server): ...
    async def on_shutdown(self, server): ...

    def configure_app(self, app, server):
        app.include_router(router)

    def public_paths(self):
        return PublicPaths(exact=("/api/my-product/status",))


extension = Extension()
```

Rules:

- Extensions load once per process, sorted by entry point name. An extension
  that fails to import is logged and skipped.
- An exception in `on_startup` stops the server from starting. The extensions
  that already started get `on_shutdown` in reverse order, then the runtime
  is stopped and the database closed, so a failed first-run database bind can
  be retried. `on_shutdown` runs only for extensions whose startup finished
  (an extension without `on_startup` counts as started).
- A failing `on_shutdown` is logged, and the other extensions still shut down.
- Public paths must start with `/api/`. A route listed there must
  authenticate the caller itself.
- Agent tools, skills, middleware hooks, and IM channels belong in harness
  plugins (see [plugin-package.md](plugin-package.md)), not here.
