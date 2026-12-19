# CLI Reference

`lingdawork` is a single Click app installed as `lingdawork` on `pip install lingdawork`.
It is registered in `src/lingdawork/cli/main.py`; commands are loaded
lazily from `src/lingdawork/cli/registry.py`.

```
$ lingdawork --help
Usage: lingdawork [OPTIONS] COMMAND [ARGS]...

  LingDaWork command-line interface.

Options:
  -v, --version           Show the installed lingdawork version.
  --user TEXT             Default --user for subcommands (admin acting on behalf
                          of a user). [env: LINGDAWORK_USER]
  --agent TEXT            Default --agent for subcommands. [env: LINGDAWORK_AGENT]
  --json                  Emit machine-readable JSON for list-style commands.
  -h, --help              Show this message and exit.

Commands:
  acp        Run LingDaWork agent as ACP server (stdio).
  admin      Admin commands.
  agent      Agent lifecycle commands.
  backup     Export and restore LingDaWork backups.
  bridge     Manage remote LingDaWork bridge peers.
  chat       [deprecated] Alias for `lingdawork chats`.
  chats      Chat REPL and session management.
  cls        Configure and test Tencent Cloud CLS tracing.
  channel    Channel management commands.
  clean      Remove CLI state or wipe all of ~/.lingdawork.
  completion Shell completion utilities.
  config     CLI state (base URL, defaults).
  cron       Cron job management commands.
  init       Bootstrap a LingDaWork server install.
  migrate    Migrate an OpenClaw or Hermes Agent setup into an expert.
  models     Model catalog and active-model settings.
  plugin     Install and manage plugins.
  provider   Provider management (admin write).
  run        Run lingdawork-server in the foreground.
  service    System service lifecycle (start/stop/restart/status).
  skills     Per-agent skill enable/disable.
  update     Check for and install a newer LingDaWork release.
  user       User management commands.
  version    Show the installed lingdawork version.
```

> **Tip.** Regenerate the per-subcommand listings below with
> `make docs-cli` (each `lingdawork <cmd> --help` is captured to stdout).

## Global options

| Option | Env | Effect |
|--------|-----|--------|
| `--user NAME` | `LINGDAWORK_USER` | Default `--user` for subcommands (admin acting on behalf of a user) |
| `--agent ID` | `LINGDAWORK_AGENT` | Default `--agent` for subcommands |
| `--json` | — | Emit machine-readable JSON for list-style commands |
| `-v, --version` | — | Print version and exit |

## Transport layers

LingDaWork commands pick one of these transports:

| Layer | When | Login? | Examples |
|-------|------|--------|----------|
| **Offline** (local DB only) | Need to read/write `~/.lingdawork` without a running server | No | `init`, `backup`, `plugin`, `agent list`, `chats list/get/create/update/delete`, `cron list`, `user *`, `admin overview/audit`, `models presets/list/active`, `cls config`, `bridge list/get` |
| **Attach** (HTTP / WS) | Need a live `lingdawork run` process (IM, streams, model pulls) | Yes (`lingdawork user login`) | `chats send/repl`, `models ollama-*`, `skills enable/disable`, `provider test` |
| **Live channel status** | Query the running gateway | `LINGDAWORK_ACCESS_TOKEN` | `channel status` |
| **Embedded** (in-process) | CLI boots `LingDaWorkServer` for a single command | No | `channel test/probe`, `lingdawork acp`, `lingdawork chats repl`, `lingdawork chats send` (defaults to embedded), `lingdawork agent create/from-expert/start/stop/reload` |
| **Embedded (bridge)** | In-process `BridgeManager` (no full server); CLI cannot keep the WS after exit | No | `bridge probe/create/patch/delete/connect/disconnect/agents` |

The dashboards and HTTP callers manage their own JWTs and do **not**
share `~/.lingdawork/cli_state.json`.

## `lingdawork cls`

Run `lingdawork cls config` on the target machine under the LingDaWork service account, using
the service's `LINGDAWORK_HOME` (default `~/.lingdawork`). It saves to the instance database
without a running server or an `LINGDAWORK_ACCESS_TOKEN`. Restart LingDaWork to apply the settings.

For a live update, explicitly pass `lingdawork cls --server-url URL config ...`.
The `show`, `test`, and `create-api-key` commands also use HTTP. These operations
require a LingDaWork access token with the `observability` permission. Set
`LINGDAWORK_ACCESS_TOKEN` in scripts or enter it at the terminal prompt.
HTTP commands default to `http://127.0.0.1:8088` and support `LINGDAWORK_SERVER_URL`.
Setting this variable alone keeps `config` local.

Deployments can also supply `LINGDAWORK_AGENTOBS_ENABLED=1`, `CLS_ENDPOINT`,
`CLS_TOPIC_ID`, and `CLS_API_KEY` in the service environment or in
`$LINGDAWORK_HOME/env` and restart LingDaWork. This fallback takes effect when neither
CLS nor Langfuse is configured and enabled in the database.

```bash
lingdawork cls config
lingdawork cls config --new --region ap-guangzhou --app-name lingdawork-prod
lingdawork cls config --existing --region ap-guangzhou --topic-id YOUR_TRACE_TOPIC_ID
lingdawork cls config --cls-endpoint ap-guangzhou.cls.tencentcs.com --cls-topic-id YOUR_TRACE_TOPIC_ID --cls-api-key YOUR_CLS_API_KEY
lingdawork cls create-api-key --region ap-guangzhou --application-id agent-app-xxxx --name lingdawork-key
lingdawork cls show
lingdawork --json cls test
```

The wizard offers a new application, an existing Trace Topic ID, or a selection
from the region's applications. The new-application flow reuses a matching name
and access type on a repeat run. Binding a known Topic ID works with either a
CLS API Key (`x-cls-apikey`, no CAM policy required) or push-only AK/SK
credentials. Enabling CLS switches an active Langfuse backend to CLS when LingDaWork applies
the settings.

For API Key authentication, pass `--cls-endpoint`, `--cls-topic-id`, and
`--cls-api-key` (or set `CLS_ENDPOINT` and `CLS_API_KEY`, or pass
`--auth-mode api_key` and enter the key at the hidden prompt). `--cls-endpoint`
accepts a standard CLS domain (such as `ap-guangzhou.cls.tencentcs.com` or
`https://ap-guangzhou.cls.tencentyun.com/v1/traces`, automatically inferring the
region and public/internal network) or a custom OTLP URL. For Cloud API
keys, enter `SecretId` and `SecretKey` at the hidden prompts or supply
`TENCENTCLOUD_SECRET_ID` and `TENCENTCLOUD_SECRET_KEY` together. When both are
present without `--auth-mode`, `CLS_API_KEY` takes precedence (except with
`--new`, which requires Cloud API keys). Omitting credentials reuses the saved
credential for the chosen auth mode. Use `--access-type Langfuse|Agent`,
`--internal` / `--public`, and `--mask-content` / `--no-mask-content` to change
the saved options. For STS, use the server's CLS environment configuration,
including `TENCENTCLOUD_TOKEN`. Use `lingdawork cls create-api-key` to call CLS
`CreateApiKey` for an application using saved or environment Cloud API keys.

`show` identifies the active backend and displays masked settings. `test` probes
the management API and the configured OTLP ingestion endpoint from the server.
Both use the server's environment when its active backend is `cls_env`.
`config` (`configure` is also accepted as an alias) saves to the database. When switching from environment-based
tracing, it retains the active region, access type, endpoint and masking options
and uses a saved or explicitly supplied long-lived credential pair. All three commands accept
the global `--json` option before `cls`. A failed probe exits with status 1.

## `lingdawork init`

Bootstrap a fresh install (DB migrations, JWT secret, first admin).
Idempotent on the DB; pass `--force` to delete application state under `~/.lingdawork` first. The install runtime (`venv/`, `bin/`) is kept.

```
Usage: lingdawork init [OPTIONS]

  Bootstrap a LingDaWork server (~/.lingdawork dir, DB migrations, JWT secret, first admin).

Options:
  --admin-username TEXT       [env: LINGDAWORK_ADMIN_USERNAME]
  --admin-password TEXT       [env: LINGDAWORK_ADMIN_PASSWORD]
  --admin-display-name TEXT   [env: LINGDAWORK_ADMIN_DISPLAY_NAME]
  --force                     Delete LingDaWork data under ~/.lingdawork. Keeps venv/ and bin/.
  --yes                       Skip all interactive prompts.
  -h, --help                  Show this message and exit.
```

## `lingdawork run`

Start the FastAPI app in the foreground (delegates to
`lingdawork.launch.run_foreground_blocking`).

```
Usage: lingdawork run [OPTIONS]

  Start the LingDaWork server (foreground; uvicorn).

Options:
  --host TEXT                 Override LINGDAWORK_BIND_HOST.
  --port INTEGER RANGE        Override LINGDAWORK_PORT (0-65535, 0 = OS-assigned).
  --reload / --no-reload      Enable uvicorn auto-reload (dev only).
  --ssl / --no-ssl            Enable HTTPS with a self-signed cert (or a real one).
  --certfile PATH             TLS certificate (PEM).
  --keyfile PATH              TLS private key (PEM).
  --log-level [debug|info|warning|error]
  -h, --help                  Show this message and exit.
```

## `lingdawork service`

Install and manage the LingDaWork system service. The backend is detected
automatically (systemd on Linux, launchd on macOS); the scope
(`user` vs `system`) can be forced via `--scope` or
`LINGDAWORK_SERVICE_SCOPE`.

```
Usage: lingdawork service [OPTIONS] COMMAND [ARGS]...

  Manage the LingDaWork system service (systemd on Linux, launchd on macOS).

Commands:
  start     Install (if missing) and start the service.
  stop      Stop the service.
  restart   Restart the service.
  status    Print whether the service is installed / running / healthy.
```

`status` probes the HTTP health endpoint and prints journal/log hints
on failure.

On Linux, `start` and `restart` install a systemd drop-in
(`lingdawork.service.d/10-nofile.conf`) with `LimitNOFILE=65535` (user
units are capped to the process hard rlimit so systemd cannot fail to
spawn). The main unit file is not rewritten unless it is missing or
you pass `--force-install`. `restart` always runs `systemctl restart`
even if writing the drop-in fails, so an upgrade that only restarts
still comes back. To undo: delete the drop-in, then
`systemctl daemon-reload && systemctl restart lingdawork`.

## `lingdawork user`

Local-DB user management. `login` requires a running server; the
rest are offline.

```
Usage: lingdawork user [OPTIONS] COMMAND [ARGS]...

  User management commands (local DB; no server login required).

Commands:
  create    Create a new user.
  list      List all users.
  passwd    Reset a user's password (admin).
  role      Set a user's role.
  disable   Disable a user.
  delete    Delete a user.
  login     Login against a running server; stores JWT for optional remote HTTP attach.
```

## `lingdawork agent`

Lifecycle and templates. Most commands boot an embedded
`LingDaWorkServer` to operate on the local DB without a remote round-trip.

```
Usage: lingdawork agent [OPTIONS] COMMAND [ARGS]...

  Agent lifecycle commands.

Commands:
  create        Create a new agent.
  from-expert   Create an agent from a bundled expert template.
  list          List agents.
  use           Pin this agent as the default for subsequent commands.
  start         Start the agent runtime.
  stop          Stop the agent runtime.
  reload        Reload the agent runtime.
  delete        Delete the agent row (and runtime).
  experts       List bundled expert templates.
```

`create` and `from-expert` accept `--user` (admin only) to create
agents on behalf of another user. `use` writes the agent id into
`~/.lingdawork/cli_state.json` so subsequent commands default to it.

## `lingdawork chats`

Thread CRUD + interactive REPL. The REPL and `send` use an embedded
server (no separate `lingdawork run` needed); `list` / `get` / `create` /
`update` / `delete` work fully offline against `~/.lingdawork/lingdawork.db`.

```
Usage: lingdawork chats [OPTIONS] COMMAND [ARGS]...

  Thread list/history and interactive chat (CLI channel / local DB).

Commands:
  list        List conversation threads for an agent.
  get         Show message history for a thread.
  create      Start a new thread (/new equivalent).
  update      Rename or pin a thread.
  delete      Delete a thread.
  send        Send one message and stream the response.
  repl        Interactive chat REPL (embedded server + CLI gateway channel).
```

`lingdawork chat` is a deprecated alias that prints a stderr warning and
forwards to `chats`.

## `lingdawork bridge`

User-scoped LingDaWork-to-LingDaWork peer links (same surface as Dashboard **远程桥接**).
`--user` / pinned `default_user` selects the local owner. `--peer-user` is
the **remote** login. `probe` talks HTTP only; `create --connect` /
`connect` / `agents` verify the Bridge WebSocket then close it — start
`lingdawork run` to keep a link alive (auto-reconnect).

```
Usage: lingdawork bridge [OPTIONS] COMMAND [ARGS]...

  Manage remote LingDaWork bridge peers (add / edit / probe / connect).

Commands:
  list        List saved bridge connections.
  get         Show one saved connection.
  probe       Test peer credentials (login + list experts).
  create      Add a peer (optional Bridge WS handshake).
  patch       Update name / notes / icon / credentials / auto-reconnect.
  delete      Delete a saved connection.
  connect     Dial and verify Bridge WS, then close the CLI session.
  disconnect  Mark a connection disconnected in the local DB.
  agents      Dial, list remote experts via the tunnel, then close.
```

`probe` without `CONNECTION_ID` requires `--url` and `--peer-user`.
`probe CONNECTION_ID` reuses the stored password when `--peer-password`
is omitted. `create` always needs the remote password: pass
`--peer-password` or type it at the hidden prompt.

## `lingdawork channel`

Use `lingdawork channel kinds` to discover available types, including installed channel
plugins. `list` shows the saved channels of one agent. The CLI and dashboard
share the built-in form fields and defaults in
`src/lingdawork/infra/gateway/channels/catalog.json`.

```bash
lingdawork --json channel kinds
lingdawork channel describe telegram
lingdawork --agent AGENT_ID channel config --kind telegram
lingdawork --agent AGENT_ID channel list
lingdawork --agent AGENT_ID channel get CHANNEL_ID
lingdawork --agent AGENT_ID channel config --channel-id CHANNEL_ID
```

| Built-in kind | Manual credentials | QR binding |
|---|---|---|
| `weixin` | `bot_uin`, `token` or an `accounts` array | `bind weixin` |
| `qq` | `app_id`, `secret` | `bind qq` |
| `wecom` | `bot_id`, `secret` | `bind wecom` |
| `feishu` | `app_id`, `app_secret` | `bind feishu` or `feishu-setup --platform lark` |
| `yuanbao` | `app_key`, `app_secret` | `bind yuanbao` |
| `dingtalk` | `client_id`, `client_secret` | `bind dingtalk` |
| `telegram`, `discord`, `slack` | `bot_token` and platform-specific options | — |
| `whatsapp` | Cloud uses `access_token` and `phone_number_id`. WAHA and Evolution use `bridge_url` and optional `bridge_api_key` and `session_name`. | `bind whatsapp` for bridges |
| `xiaoyi` | `ak`, `sk`, `agent_id` | — |
| `mqtt` | `host` | — |

Run `lingdawork --agent AGENT_ID channel bind dingtalk` to start a scan. Pass
`--channel-id CHANNEL_ID` to rebind an existing channel of the same kind.
DingTalk checks the connection before saving. The interactive `config` wizard
also offers manual entry, display settings, QQ group permissions, and an
optional probe. Cancelling the wizard does not save a partial channel.

Use `--config -` to read a JSON object from standard input and keep credentials
out of shell history. The following examples assume a private local JSON file.

```bash
lingdawork --agent AGENT_ID channel probe --kind mqtt --config - < mqtt.json
lingdawork --agent AGENT_ID channel create --kind mqtt --disabled --config - < mqtt.json
lingdawork --agent AGENT_ID channel patch CHANNEL_ID --config '{"port":8883}' --enabled
lingdawork --agent AGENT_ID channel test CHANNEL_ID
lingdawork --agent AGENT_ID channel status CHANNEL_ID
lingdawork --agent AGENT_ID channel delete CHANNEL_ID
```

`patch` merges nested objects and replaces supplied arrays. Omitted credentials
and masked values keep the stored secret. To clear an optional secret, set it to
`null` or an empty string in JSON. In the interactive editor, leave password
prompts blank to keep the saved value. `get` returns `secrets_set` paths and
omits secret values. JSON list output omits configuration.

`probe` uses an embedded gateway without saving. Add `--channel-id` to test a
partial draft against stored credentials. `test` checks the saved configuration.
Both can briefly open a platform connection. `status [CHANNEL_ID]` reads the
running server's live status with `LINGDAWORK_ACCESS_TOKEN` (channels permission).
Use `LINGDAWORK_SERVER_URL` or `--server-url` to override `http://127.0.0.1:8088`.
A missing runtime record indicates unknown connectivity. Other channel commands
use the local LingDaWork installation.

## `lingdawork cron`

Local DB cron management. `run-now` requires a running `lingdawork run`
because the actual fire is dispatched through the live
`CronManager`.

```
Usage: lingdawork cron [OPTIONS] COMMAND [ARGS]...

  Cron job management commands.

Commands:
  list        List cron jobs for an agent.
  create      Create a cron job.
  delete      Delete a cron job.
  run-now     Trigger a cron job immediately.
```

`create --trigger` accepts cron expressions (`"0 9 * * *"`) and the
`interval:N` / `date:ISO8601` aliases. A `date:` job runs once and
then disables itself, whether the run succeeds or fails. If the
server is down for more than 24 hours past that time and the job
never ran, it is marked `missed` and disabled. The row stays in the
list. `--task-type text` pushes the prompt verbatim; `--task-type
agent` (default) runs the LLM and pushes the reply. `--prompt` is
required, must be non-empty and ≤ 2000 characters.

## `lingdawork provider`

Local DB provider CRUD. `test` requires a running server.

```
Usage: lingdawork provider [OPTIONS] COMMAND [ARGS]...

  Provider management commands (local DB).

Commands:
  list      List providers.
  create    Create a provider.
  delete    Delete a provider.
  test      Ping the provider (requires running server).
```

## `lingdawork models`

Provider presets and active model management.

```
Usage: lingdawork models [OPTIONS] COMMAND [ARGS]...

  Model catalog and active-model settings.

Commands:
  presets       List built-in provider templates from octop-harness.
  list          List all resolved models across enabled providers.
  active        Show or set the global default model (admin).
  config        Interactively create a provider from presets and set the active model.
  ollama-list   List local Ollama models (requires a running server).
  ollama-pull   Pull a model via Ollama (requires a running server).
  ollama-rm     Remove a local Ollama model (requires a running server).
```

## `lingdawork skills`

Per-agent skill enable / disable. All subcommands need a running
server (the dashboard's Skill Hub and bundled `~/.lingdawork/skills/`
library are queried at boot).

```
Usage: lingdawork skills [OPTIONS] COMMAND [ARGS]...

  Manage agent skills (enable / disable / list).

Commands:
  list      List skills for an agent.
  enable    Enable a skill for the agent.
  disable   Disable a skill for the agent.
  config    Show / edit the per-agent skills config.
```

## `lingdawork admin`

Local DB admin operations. `rotate-jwt-secret` works without a
running server (it edits the SQLite secret row directly).

```
Usage: lingdawork admin [OPTIONS] COMMAND [ARGS]...

  Admin commands (local DB).

Commands:
  overview             Show admin overview (user count, agent state distribution).
  audit                Show audit log entries.
  providers            Global (admin) providers.
  rotate-jwt-secret    Rotate the JWT secret directly via the local DB.
```

## `lingdawork captcha`

Login captcha maintenance against the local database. Works fully offline
(edits the SQLite settings row directly) — the escape hatch for when a
misconfigured captcha provider (wrong keys, unreachable vendor, hostname
not allowlisted) locks everyone out of the dashboard, since the settings
UI itself requires login to reach.

```
Usage: lingdawork captcha [OPTIONS] COMMAND [ARGS]...

  Login captcha maintenance against the local database.

Commands:
  reset    Clear stored captcha settings so login falls back to the slider default.
```

Boot-env captcha (`LINGDAWORK_CAPTCHA_*`) is not touched by `reset` — unset
those in the environment file if they are the actual lockout cause.
Restart `lingdawork run` (if already running) for the change to apply.

## `lingdawork backup`

Export and restore LingDaWork backups. Works fully offline.

```
Usage: lingdawork backup [OPTIONS] COMMAND [ARGS]...

  Backup and restore database + local agent workspaces.

Commands:
  create     Create a backup archive (DB + workspaces + config).
  restore    Restore a backup archive into ~/.lingdawork.
  auto       Automatic backup status and one-shot run.
```

### `lingdawork backup auto`

Automatic backups are scheduled **inside** a running `lingdawork run` process
(via the same system-job mechanism as TLS renewal). Configure in
`config.json` under `backup`, with env overrides
`LINGDAWORK_BACKUP_AUTO_ENABLED`, `LINGDAWORK_BACKUP_SCHEDULE`,
`LINGDAWORK_BACKUP_RETENTION_COUNT`, or via the dashboard Backup settings.

```
Usage: lingdawork backup auto [OPTIONS] COMMAND [ARGS]...

Commands:
  status  Print automatic backup settings from config.json.
  run     Create one automatic backup now and prune by retention.
```

Default schedule when enabled: `cron:0 4 * * *` (daily 04:00, server
timezone). Automatic archives are named `lingdawork-auto-backup-*.tar.gz`;
retention only deletes those files and never touches manual
`lingdawork-backup-*.tar.gz` archives.

## `lingdawork update`

Check for and install a newer LingDaWork release from the configured
channel (PyPI by default).

```
Usage: lingdawork update [OPTIONS]

  Check for and install a newer LingDaWork release.

Options:
  --check / --no-check     Only check; do not install.
  --channel TEXT           Release channel (pypi, testpypi, custom index).
  -h, --help               Show this message and exit.
```

## `lingdawork plugin`

Install and manage third-party plugins (drop into `~/.lingdawork/plugins/`).
The same plugin manager powers the dashboard's "Plugins" page.

LingDaWork also **seeds bundled plugins** into `~/.lingdawork/plugins/` during
`lingdawork init` and every `lingdawork run` start. They are listed in Admin →
Plugins but stay **globally disabled** until you turn them on. An id
already recorded in `config.json` → `bundled_plugins_seeded` is not
copied again after uninstall.

```
Usage: lingdawork plugin [OPTIONS] COMMAND [ARGS]...

  Install and manage plugins.

Commands:
  list       List installed plugins.
  install    Install a plugin (local path or git URL).
  uninstall  Remove an installed plugin.
  reload     Reload all installed plugins without restart.
```

## `lingdawork migrate`

Bring an existing OpenClaw or Hermes Agent setup into one LingDaWork expert. The
source is read where it lives (`~/.openclaw`, `~/.hermes`, or `--from`) and is
never modified.

```
Usage: lingdawork migrate openclaw [OPTIONS]
       lingdawork migrate hermes [OPTIONS]

Options:
  --from DIRECTORY     Source home directory (default: auto-detect).
  --agent TEXT         Expert to migrate into.
  --user TEXT          Owner of the migrated connectors.
  --skip [models|files|skills|mcp|channels]
                       Leave one kind of content out (repeatable).
  --overwrite          Replace existing workspace files and skills, and the
                       default model.
  --dry-run            Show what would happen; write nothing.
  -h, --help           Show this message and exit.
```

| Section | OpenClaw | Hermes Agent | Lands in LingDaWork as |
|---------|----------|--------------|-------------------|
| `models` | `models.providers`, `agents.defaults.model`, keys from `.env` / `env` / legacy `auth-profiles.json` | `model`, `providers` / `custom_providers`, keys from `.env` | Model providers and, when none is set yet, the default model |
| `files` | Workspace `AGENTS.md`, `SOUL.md`, `IDENTITY.md`, `USER.md`, `MEMORY.md`, `TOOLS.md`, `HEARTBEAT.md`, `memory/*.md` | `SOUL.md`, `memories/MEMORY.md`, `memories/USER.md` | Files in the expert's workspace |
| `skills` | `<workspace>/skills`, `~/.openclaw/skills` | `~/.hermes/skills` except the bundled ones | Workspace skills of the expert |
| `mcp` | `mcp.servers` | `mcp_servers` | Custom MCP servers of the acting user (stdio and streamable HTTP) |
| `channels` | `channels.*` for Telegram, Discord, Feishu, QQ, WeCom, DingTalk | The same platforms' variables in `.env` | Channels of the expert, **disabled** |

Nothing that already exists is replaced: a second run reports everything as
skipped. `--overwrite` replaces workspace files, skills and the default model;
providers, MCP servers and channels are never overwritten. Channels arrive
disabled so the old assistant and LingDaWork do not both answer on the same bot —
stop the old one, then enable the channel.

Scheduled jobs, SSE-only MCP servers, OAuth-only model logins and platforms
LingDaWork has no channel for are listed after the table and left behind. Start
with `--dry-run`; root `--json` prints the same report as JSON. The command
exits with status 1 when any item failed.

```text
$ lingdawork --agent <id> migrate openclaw --dry-run
$ lingdawork --agent <id> migrate hermes --from /srv/hermes --skip channels
```

Like `agent create`, the command boots a short-lived in-process server; if
`lingdawork run` is already running, restart it afterwards to load the migrated
providers and channels.

## `lingdawork acp`

Expose a LingDaWork agent as a stdio JSON-RPC ACP server. Boots a
standalone `LingDaWorkServer` (reads `~/.lingdawork`); does **not** require
`lingdawork run` to be running.

```
Usage: lingdawork acp [OPTIONS]

  Run LingDaWork agent as ACP server (stdio).

Options:
  --agent TEXT   Agent to expose (default: LINGDAWORK_AGENT or first agent).
  --debug        Log to stderr.
  -h, --help     Show this message and exit.
```

See [ACP integration](./acp.md) for the Zed setup example and the
runner object schema.

## `lingdawork clean`

Reset CLI state, or delete LingDaWork data under `~/.lingdawork`. `--all` keeps the
install runtime (`venv/`, `bin/`). Destructive — read the help carefully.

```
Usage: lingdawork clean [OPTIONS]

  Remove CLI state, or delete LingDaWork data under ~/.lingdawork (keeps venv/ and bin/).

Options:
  --state / --all       What to remove.
  --yes                 Skip the confirmation prompt.
  -h, --help            Show this message and exit.
```

## `lingdawork config`

Inspect / edit `~/.lingdawork/cli_state.json` (default base URL, user,
agent).

```
Usage: lingdawork config [OPTIONS] COMMAND [ARGS]...

  CLI state (base URL, defaults).

Commands:
  show       Print the current CLI state.
  set-user   Pin the default --user.
```

## `lingdawork completion` / `lingdawork version`

```text
$ lingdawork completion show bash   # dump a shell snippet
$ lingdawork completion install     # append to ~/.zshrc / ~/.bashrc
$ lingdawork version                # print the installed lingdawork version
```

## CLI state file

`~/.lingdawork/cli_state.json` stores:

```json
{
  "base_url": "http://127.0.0.1:8088",
  "token": null,
  "default_user": null,
  "default_agent": null
}
```

The path is exposed as `lingdawork.cli.support.state.default_state_path()`
and can be overridden via `LINGDAWORK_HOME`. Delete the file to log out
the CLI without hitting the server. The dashboard and HTTP callers
do not share this file — they manage their own tokens.
