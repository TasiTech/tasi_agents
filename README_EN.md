# TASI Agents

[简体中文](README.md) · English

TASI Agents is a multi-user agent platform for server and private-network deployments. Users work with conversations, projects, knowledge bases, and workflows in the WebUI. Administrators manage models, execution sandboxes, and tool policies. The backend exposes FastAPI REST and WebSocket interfaces. The frontend uses React, TypeScript, and Vite.

## Features

| Area | What you can do |
| --- | --- |
| Agents and workflows | Run LLM chat, read-only RAG, `LoopAgent`, `LiveAgent`, and `WorkflowAgent`. Configure models, prompts, and tools in the WebUI. Save agent drafts, publish versions, and roll back. |
| Conversations and projects | Assign new or existing conversations to projects and branch from a message in history. Reconnect to background runs or cancel an active run. |
| Files and knowledge bases | Attach a file to a conversation or index it for reuse. Use keyword, vector, hybrid, regex, and image retrieval where supported by the backend. Compare retrieval results with a fixed set of questions. Preview and download generated files in chat. |
| Skills and MCP | Users can upload their own `SKILL.md` skill archives. Administrators configure stdio and Streamable HTTP services under **MCPs**, then discover tools for agents and workflows. |
| Sandboxes and approvals | Run tool-enabled agents in per-user sandboxes. Administrators set resource limits, network access, approval rules, and on-demand tool discovery, and manage approved images and user containers. |
| Teams, scheduled tasks, and audit | Share agents and knowledge bases within teams, schedule tasks, and review usage rankings, trends, and task records in **Audit**. |
| Integrations | Use streaming text, duplex voice, and OpenAI Realtime-compatible interfaces. Publish saved agent and workflow configurations as embeddable chat. |

## Quick start

### Install a Linux offline package

Use a package for the target host's architecture, **Linux amd64 or arm64**. The target needs Docker Engine, Bash, Python 3.6+, and the verification and extraction tools listed in the [offline installation guide](docs/offline_sandbox.md). Kata is the default and requires KVM plus the kernel interfaces used by the bundled runtime.

On the target host, set `pkg` to the package's actual basename.

```bash
pkg=tasi-agents-api-webui-external-release-01-amd64
sha256sum -c "$pkg.tar.gz.sha256"
tar -xzf "$pkg.tar.gz"
cd "$pkg"
sudo bash ./install.sh --http api webui
```

- **Docker with runc** uses `sudo bash ./install.sh --sandbox docker --http api webui`. It runs without KVM and shares the host kernel.
- **HTTPS** uses `--https --tls-cert /path/to/server.crt --tls-key /path/to/server.key` in place of `--http`. The certificate must match the hostname or IP used by the browser. Use HTTP only for local testing on a trusted network.
- The offline package binds to `0.0.0.0` by default. The WebUI uses port `8501` and the API uses `10706`. Open the server's actual hostname or IP in a browser. The WebUI reaches the API through the same-origin `/api/` proxy.

### First use

1. Sign in with the initial administrator account. The default username is `admin`. Set `DEFAULT_ADMIN_USERNAME` and `DEFAULT_ADMIN_PASSWORD` in the extracted package's `.env` before installation to supply credentials. Otherwise, the installer saves a generated password to `.bootstrap/admin-password`.
2. In **Settings**, enter the model endpoint, model name, and credentials. The API service needs network access to the model service.
3. In **Sandbox → Execution Sandbox**, check the runtime and default image. Private access rules accept private IPv4 addresses, CIDRs, and IP addresses with a port or port range. Use the host's LAN IP and explicit ports for a service on that host.
4. In **Chat**, select an agent and start a conversation. For tool tasks, verify that the sandbox is ready and select the required tools, skills, or MCP services in the agent or workflow configuration.

In the installation directory, use `sudo bash ./startup.sh` to start services and `sudo bash ./shutdown.sh` to stop them. Use `--reuse-workspace` when reinstalling over an existing workspace. See the [offline installation guide](docs/offline_sandbox.md) for upgrades and uninstall options.

## Development

Use Python 3.12 or 3.13 on Linux and macOS. The Windows setup script uses Python 3.12. The frontend uses Node.js and npm. The WebUI container build uses Node.js 22.

From the repository root, install dependencies and start the API in the first terminal. Supply the initial administrator password on the first run.

```bash
bash ./scripts/dev/install_env.sh --sandbox docker
read -r -s -p 'Initial admin password: ' DEFAULT_ADMIN_PASSWORD
printf '\n'
export DEFAULT_ADMIN_PASSWORD
TASI_COOKIE_SECURE=false bash ./scripts/dev/run_server.sh
```

Start the WebUI in a second terminal.

```bash
bash ./scripts/dev/run_webui.sh --port 5173 --strictPort
```

On Windows PowerShell, run the last line in a separate terminal.

```powershell
.\scripts\dev\install_env.ps1
$password = Read-Host "Initial admin password" -AsSecureString
$env:DEFAULT_ADMIN_PASSWORD = [System.Net.NetworkCredential]::new("", $password).Password
$env:TASI_COOKIE_SECURE = "false"
.\scripts\dev\run_server.ps1

.\scripts\dev\run_webui.ps1 --port 5173 --strictPort
```

The development API listens at `http://127.0.0.1:10706`. Open the WebUI at `http://127.0.0.1:5173`. Set `TASI_DEV_API_URL` to give Vite a different API upstream. Install LibreOffice on the host when developing from source and working with Office conversion.

In a Python environment with the project dependencies installed, run `python -m src.cli.text_chat_cli --help` for the local text CLI.

### Basic Docker Compose

Use the repository Compose file to run the API and WebUI. For first startup, copy `.env.example` to `.env` and set `DEFAULT_ADMIN_PASSWORD`. Set `TASI_COOKIE_SECURE=false` in that file for local HTTP testing.

```bash
docker compose --env-file .env -f docker/docker-compose.yml up -d --build
```

Compose publishes the WebUI on `8501` and the API on `10706`, bound to `127.0.0.1` by default. Tool execution needs a configured execution backend. Use the offline package to install the bundled sandbox with the application services.

## Architecture

```mermaid
flowchart LR
    Client["Browser or API client"] --> API["FastAPI · authentication, sessions and APIs"]
    API --> Runtime["Run service · jobs, events and approvals"]
    API --> Storage["Platform storage · accounts, history, KBs and managed images"]
    Runtime --> Model["Models and authorized retrieval"]
    Runtime --> Executor["Execution controller or standalone VM node"]
    Executor --> Sandbox["Per-user sandbox · session workspace and tools"]
```

The platform handles tool-free LLM chat and read-only RAG. The execution backend runs `LoopAgent`, `LiveAgent`, and `WorkflowAgent` tool tasks in isolated environments, with model calls and restricted retrieval mediated by the platform. If the execution backend is unavailable, tool requests fail. Tool-free chat and read-only retrieval can still run.

In the offline Docker deployment, the controller manages user containers. The platform workspace stores account resources, conversation history, and job state. Tool files live in the sandbox session workspace. Model, indexing, and voice services are configured for each deployment.

```text
src/
├── app.py, routers/, api/       FastAPI entry point, routes, and service interfaces
├── agent/
│   ├── runtime/                Background runs, approvals, usage, and discovery
│   ├── vm/                     Execution controller, workers, images, and file transfer
│   ├── tools/, workflow/       Tools, skills, MCP, and workflow runtime
│   └── providers/             Model protocol adapters
├── doc_processor/, knowledge_base/  Document processing, indexing, and retrieval
└── webui/                     React WebUI
resource/                     Bundled agent templates, skills, and MCP examples
config/                       Service configuration
docker/                       Container images and Compose
scripts/dev/, scripts/release/  Development launchers and offline packaging
```

## Build and validate

On a Linux build host that matches the target architecture, choose one of these commands.

```bash
bash scripts/release/build.sh --platform amd64 --variant api-webui-external --version release-01-amd64
bash scripts/release/build.sh --platform arm64 --variant api-webui-external --version release-01-arm64
```

The build produces `dist/tasi-agents-<variant>-<version>.tar.gz` and its checksum. The default package includes the API, WebUI, execution controller, worker image, Kata offline media, and an Ubuntu 24.04 sandbox image for the target architecture. The Ubuntu image ships inside the package. See the [build guide](docs/install_en.md#8-build-an-offline-package) for variants with local MinerU, vector, or voice services.

## Regression tests

Run the API regression suite with the script below. It uses a temporary workspace and SQLite test data and requires the API and development dependencies. The application server does not need to be running. The script accepts pytest filtering and reporting options and exits with a nonzero status on failure.

```bash
uv run --group api --group dev python scripts/dev/run_api_tests.py
uv run --group api --group dev python scripts/dev/run_api_tests.py -k generation -x
uv run --group api --group dev --with coverage python scripts/dev/run_api_tests.py --coverage
```

If the dependencies are already installed, run `python scripts/dev/run_api_tests.py` with that environment's Python. Run the full Python suite and frontend checks separately.

```bash
uv run --group full --group dev python -m pytest -q
npm --prefix src/webui run build
npm --prefix src/webui run test:security
```

## APIs and documentation

| Interface | Purpose |
| --- | --- |
| `POST /chat/runs` · `GET /chat/runs/{id}/events` | Start a background conversation and subscribe to events |
| `POST /chat/interact_chat` | Connection-based streaming chat |
| `WS /chat/bi_streaming_chat` · `WS /v1/realtime` | Duplex voice and Realtime compatibility |
| `GET /history/projects` · `PUT /history/session_project` | List projects and assign conversations |
| `POST /kb/knowledge_retrieval` | Knowledge base retrieval |

The WebUI uses session cookies and CSRF protection. Standalone API clients use a Bearer token from `/user/login`. Requests through the WebUI origin add the `/api` prefix. See the [API reference](docs/api_en.md) for request and authentication examples.

- [Installation and deployment](docs/install_en.md) · [Offline installation](docs/offline_sandbox.md) · [Configuration](docs/config_en.md)
- [Architecture](docs/architecture_en.md) · [Agent runs and tool approvals](docs/agent_runtime.md) · [Sandbox networking](docs/docker_online_sessions.md)
- [Agent versions](docs/agent_versions.md) · [Workflows](docs/workflow_config_en.md) · [MCP integration](docs/mcp_demos.md)
- [Knowledge retrieval](docs/kb_retrieval.md) · [Retrieval comparisons](docs/kb_tuning.md) · [Teams and multi-server deployment](docs/collaboration.md)
- [Usage and quotas](docs/usage.md) · [Chat embedding](docs/web_chat_embed.md) · [Realtime API](docs/gpt_realtime_api_en.md)
