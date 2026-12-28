# TASI Agents

简体中文 · [English](README_EN.md) · [1.2.0 发布说明](docs/release_notes_1.2.0.md)

TASI Agents 是面向服务器和内网部署的多用户智能体平台。用户通过 WebUI 使用会话、项目、知识库和工作流，管理员统一管理模型、执行沙箱和工具策略。后端提供 FastAPI REST 和 WebSocket 接口，前端使用 React、TypeScript 和 Vite。

## 功能

| 功能 | 使用方式 |
| --- | --- |
| 智能体与工作流 | 使用 LLM 问答、只读 RAG、`LoopAgent`、`LiveAgent` 和 `WorkflowAgent`。在 WebUI 配置模型、提示词和工具，管理智能体草稿、发布和回滚。 |
| 会话与项目 | 将新建或已有会话归入项目，查看历史或从指定消息建立分支。后台聊天可以在页面重连后继续查看，也可以取消任务。 |
| 文件与知识库 | 上传会话附件或将文档加入知识库。按后端支持使用关键词、向量、混合、正则表达式及图片检索，或用固定问题集对比检索调整前后的结果。聊天支持预览和下载生成的文件。 |
| 技能与 MCP | 用户可上传自己的 `SKILL.md` 技能包。管理员在「数据接入」配置 stdio 或 Streamable HTTP MCP 服务，发现工具后可在智能体和工作流中选用。 |
| 沙箱与审批 | 工具型智能体在用户隔离环境中运行。管理员配置执行资源、联网策略、工具审批和按需加载，管理受管镜像及用户容器。 |
| 团队、定时任务和审计 | 在团队内共享智能体与知识库，创建定时任务，在「审计」查看用量排名、趋势和任务记录。 |
| 对外接入 | 提供流式文本、双向语音 WebSocket 和 OpenAI Realtime 兼容接口。已保存的智能体和工作流可生成网页嵌入代码。 |

## 快速开始

### 安装 Linux 离线包

使用与目标主机架构一致的 **Linux amd64 或 arm64** 安装包。目标主机需安装 Docker Engine，并具备 Bash、Python 3.6+ 和 [离线安装指南](docs/offline_sandbox.md)列出的校验与解压工具。默认使用 Kata，宿主机须支持 KVM 和随包运行时所需的内核接口。

在目标机上执行以下命令，将 `pkg` 替换为实际包名。

```bash
pkg=tasi-agents-api-webui-external-release-01-amd64
sha256sum -c "$pkg.tar.gz.sha256"
tar -xzf "$pkg.tar.gz"
cd "$pkg"
sudo bash ./install.sh --http api webui
```

- **使用普通 Docker（runc）**时，将安装命令改为 `sudo bash ./install.sh --sandbox docker --http api webui`。该模式无需 KVM，容器共享宿主机内核。
- **使用 HTTPS** 时，替换 `--http` 为 `--https --tls-cert /path/to/server.crt --tls-key /path/to/server.key`。证书须匹配浏览器访问的域名或 IP。HTTP 适合受信网络的本地调试。
- 离线包默认绑定 `0.0.0.0`。WebUI 使用 `8501`，API 使用 `10706`。浏览器打开服务器实际 IP 或域名，WebUI 通过同源 `/api/` 访问后端。

### 第一次使用

1. 使用初始化管理员登录。默认用户名为 `admin`。安装前可在包目录的 `.env` 设置 `DEFAULT_ADMIN_USERNAME` 和 `DEFAULT_ADMIN_PASSWORD`。未配置密码时，安装器将生成的密码保存在 `.bootstrap/admin-password`。
2. 在「设置」配置可从 API 服务访问的模型地址、模型名和凭据。基础离线包需要接入已部署的模型服务。
3. 在「沙箱 → 执行沙箱」核对运行方式与默认镜像。启用内网访问后，可以使用私有 IP、CIDR 或 `IP:端口范围` 授权目标。本机服务使用明确的局域网 IP 和端口。
4. 在「会话」选择智能体开始对话。需要调用工具时，先确认沙箱就绪，并在智能体或工作流中配置所需工具、技能或 MCP 服务。

在安装目录使用 `sudo bash ./startup.sh` 启动，使用 `sudo bash ./shutdown.sh` 停止。在已有部署上重新安装时，可用 `--reuse-workspace` 保留工作区。升级和卸载选项见 [离线安装指南](docs/offline_sandbox.md)。

## 源码开发

Linux 和 macOS 使用 Python 3.12 或 3.13，Windows 安装脚本使用 Python 3.12。前端使用 Node.js 和 npm，WebUI 容器构建使用 Node.js 22。

在仓库根目录安装依赖，在终端一启动 API。首次启动须提供管理员密码。

```bash
bash ./scripts/dev/install_env.sh --sandbox docker
read -r -s -p 'Initial admin password: ' DEFAULT_ADMIN_PASSWORD
printf '\n'
export DEFAULT_ADMIN_PASSWORD
TASI_COOKIE_SECURE=false bash ./scripts/dev/run_server.sh
```

在终端二启动 WebUI。

```bash
bash ./scripts/dev/run_webui.sh --port 5173 --strictPort
```

Windows PowerShell 对应命令如下。在另一个终端运行最后一行。

```powershell
.\scripts\dev\install_env.ps1
$password = Read-Host "Initial admin password" -AsSecureString
$env:DEFAULT_ADMIN_PASSWORD = [System.Net.NetworkCredential]::new("", $password).Password
$env:TASI_COOKIE_SECURE = "false"
.\scripts\dev\run_server.ps1

.\scripts\dev\run_webui.ps1 --port 5173 --strictPort
```

本地 API 地址为 `http://127.0.0.1:10706`，WebUI 地址为 `http://127.0.0.1:5173`。自定义 API 地址时，用 `TASI_DEV_API_URL` 指定 Vite 的代理目标。若使用源码运行并需要 Office 转换，在宿主机安装 LibreOffice。

本地文本 CLI 的用法可用 `python -m src.cli.text_chat_cli --help` 查看。在已安装依赖的 Python 环境中运行。

### 基础 Docker Compose

只需运行 API 和 WebUI 时，可直接使用仓库的 Compose 文件。本机首次启动前复制 `.env.example` 为 `.env`，填写 `DEFAULT_ADMIN_PASSWORD`。本机 HTTP 调试时在该文件中设置 `TASI_COOKIE_SECURE=false`。

```bash
docker compose --env-file .env -f docker/docker-compose.yml up -d --build
```

此方式默认在 `127.0.0.1` 发布 WebUI `8501` 和 API `10706` 两个端口。它启动 API 与 WebUI，工具执行需要另配可用的执行后端。需要直接部署套装沙箱时使用离线包。

## 架构

```mermaid
flowchart LR
    Client["浏览器或第三方客户端"] --> API["FastAPI · 登录、会话和业务接口"]
    API --> Runtime["运行服务 · 后台任务、事件和审批"]
    API --> Storage["平台存储 · 账号、会话、知识库和受管镜像"]
    Runtime --> Model["模型服务与授权检索"]
    Runtime --> Executor["执行控制器或独立 VM 节点"]
    Executor --> Sandbox["每用户隔离环境 · 会话工作区与工具执行"]
```

无工具的 LLM 问答和只读 RAG 由平台处理。`LoopAgent`、`LiveAgent` 和 `WorkflowAgent` 的工具任务通过执行后端进入隔离环境，模型调用和受限检索由平台代理。执行后端不可用时，工具请求失败，普通问答和只读检索仍可使用。

离线 Docker 部署中，控制器使用 Docker 管理用户容器。平台工作区保存账号资源、会话记录和后台任务状态，工具工作文件在沙箱的会话工作区中。模型、索引和语音服务可按部署配置接入。

```text
src/
├── app.py、routers/、api/       FastAPI 入口、路由和业务接口
├── agent/
│   ├── runtime/                后台任务、审批、用量和按需发现
│   ├── vm/                     执行控制器、工作进程、镜像与文件传输
│   ├── tools/、workflow/       工具、技能、MCP 和工作流运行时
│   └── providers/             模型协议适配
├── doc_processor/、knowledge_base/  文档处理、索引与检索
└── webui/                     React WebUI
resource/                     内置智能体模板、技能和 MCP 示例
config/                       服务配置
docker/                       容器镜像和 Compose
scripts/dev/、scripts/release/  开发启动与离线发布
```

## 构建与验证

在与目标架构匹配的 Linux 构建机上运行。根据发布目标选择以下一条命令。

```bash
bash scripts/release/build.sh --platform amd64 --variant api-webui-external --version release-01-amd64
bash scripts/release/build.sh --platform arm64 --variant api-webui-external --version release-01-arm64
```

默认生成 `dist/tasi-agents-<变体>-<版本>.tar.gz` 和校验文件。包内包含 API、WebUI、执行控制器、工作镜像、Kata 离线介质和对应架构的 Ubuntu 24.04 沙箱镜像。Ubuntu 镜像随安装包交付。需要本地 MinerU、向量服务或语音服务时，按 [安装与构建指南](docs/install.md#8-构建离线安装包)选择对应变体。

## 回归测试

用下面的脚本回归 API。它用临时工作区和 SQLite 测试数据验证接口，需先安装项目的 API 和开发依赖，无需启动应用服务。脚本支持 pytest 的筛选和报告参数，测试失败时返回非零退出码。

```bash
uv run --group api --group dev python scripts/dev/run_api_tests.py
uv run --group api --group dev python scripts/dev/run_api_tests.py -k generation -x
uv run --group api --group dev --with coverage python scripts/dev/run_api_tests.py --coverage
```

已安装依赖时，可直接用该环境的 Python 执行 `python scripts/dev/run_api_tests.py`。完整 Python 测试和前端检查可单独运行。

```bash
uv run --group full --group dev python -m pytest -q
npm --prefix src/webui run build
npm --prefix src/webui run test:security
```

## 接口与文档

| 接口 | 用途 |
| --- | --- |
| `POST /chat/runs` · `GET /chat/runs/{id}/events` | 创建后台对话并订阅事件 |
| `POST /chat/interact_chat` | 连接式流式对话 |
| `WS /chat/bi_streaming_chat` · `WS /v1/realtime` | 双向语音与 Realtime 兼容接口 |
| `GET /history/projects` · `PUT /history/session_project` | 项目列表与会话归档 |
| `POST /kb/knowledge_retrieval` | 知识库检索 |

登录后的网页使用会话 Cookie 和 CSRF 保护。独立 API 客户端通过 `/user/login` 获取 Bearer 令牌。通过 WebUI 入口访问时，API 路径加 `/api` 前缀。请求结构和鉴权示例见 [API 文档](docs/api.md)。

- [安装与部署](docs/install.md) · [离线安装](docs/offline_sandbox.md) · [配置说明](docs/config.md)
- [架构设计](docs/architecture.md) · [Agent 运行与工具审批](docs/agent_runtime.md) · [沙箱联网](docs/docker_online_sessions.md)
- [智能体版本](docs/agent_versions.md) · [工作流](docs/workflow_config.md) · [MCP 接入](docs/mcp_demos.md)
- [知识库检索](docs/kb_retrieval.md) · [检索效果对比](docs/kb_tuning.md) · [团队与多服务器](docs/collaboration.md)
- [使用统计与配额](docs/usage.md) · [网页嵌入](docs/web_chat_embed.md) · [Realtime 接口](docs/gpt_realtime_api.md)
