# Agent 执行沙箱

## Kata 部署的执行方式和镜像保存

管理员在「沙箱 → 执行沙箱」选用 Docker 或「原生沙箱 (Linux bubblewrap)」。原生模式仍使用每用户的 Kata 隔离环境，每个会话再由 Bubblewrap 限定可见的目录和命名空间。保存后，新任务使用所选方式。切回 Docker 时可以继续使用上一次选中的镜像。Bubblewrap 启动验收未通过时，控制器只开放 Docker 模式。

在「用户容器」中选中没有运行或排队任务的容器，点「保存为镜像」。镜像保留容器使用的基础系统，以及最近一次已结束会话中通过 `install_package` 安装的离线 Python 包版本。启用该镜像后，新会话从受管的离线仓库恢复这些依赖。会话文件仍留在各自的工作区。保存的镜像会显示在「Docker 镜像管理」，管理员可以启用、导出或删除。

## 多用户 Web 服务的虚拟机模式

**默认强制使用虚拟机。** 平台在创建智能体前决定执行位置。普通用户、智能体配置、旧版快照和聊天参数均不能更换后端。未配置节点时仅开放无工具的 LLM 和只读 RAG 问答，工具请求会被拒绝。管理员也没有自动豁免。

### 配置执行节点

[离线发布指南](vm_release.md)介绍如何在部署时统一指定执行节点、授权名单和双向 TLS 文件。已有的管理员配置继续优先于部署默认值。网页不要求填写这些字段。「沙箱 → 执行沙箱」显示运行中的虚拟机数量、活跃会话和排队任务。没有可用数据时显示横线。连接成功后还可查看节点报告的资源和超时限制。

切换节点或升级前先暂停提交，等待旧任务完成并关闭旧虚拟机。切换节点不会自动迁移用户数据盘。升级时重启所有 API 和后台进程。单独设置旧版 `TASI_REQUIRE_VM=false` 不会启用本机执行。

### Docker 镜像管理

管理员可在「沙箱 → Docker 镜像管理」上传、导出和删除离线 `docker save` 镜像包。无需连接执行节点。支持 `.tar`、`.tar.gz` 和 `.tgz`。上传和展开后的大小默认均不得超过 8 GiB。部署内按整包 SHA-256 去重，导出时复核摘要，下载保留原始字节。镜像包保存在 `workspace/.sandbox-control/vm-images/`。请为上传暂存、校验和持久化预留磁盘空间。

上传仅检查归档结构和镜像元数据，镜像内容仍需在受信环境审核。按[模板制作流程](../scripts/vm/README.md)离线发布，上传或删除镜像包不会影响正在运行的虚拟机。虚拟机模式不会连接 Web 主机的 Docker 引擎。如果有原部署上传或从实例保存的记录，页面会在「历史受管镜像」中只读列出，实际镜像仍归原 Docker 环境管理。

### 任务执行方式

| 任务 | 强制模式的处理方式 |
| --- | --- |
| 无工具的内置 `LLMAgent` 和只读 `RAGAgent` | 平台处理，知识库按登录用户授权。无须为问答启动虚拟机 |
| `LoopAgent`、`LiveAgent`、`WorkflowAgent` | 整轮进入用户 VM，包括工具选择、工作流调度和文件操作。模型请求和受限知识库检索由平台代理并计量 |
| 普通聊天、后台任务、Live 任务和定时任务 | 使用相同的准入策略。Live 任务使用统一后台任务服务，原有独立 Live 队列在严格模式下不接单 |
| 旧版实时工具、用户自定义 Python 插件、远程 MCP、独立派生任务、知识库文档入库 | 当前版本未接入这些能力，强制模式不在 Web 主机上执行它们。已有知识库仍可检索 |

**使用示例**。同一用户在两个会话里分别制作名为 `报告.xlsx` 的文件。两个任务共用一台 KVM 虚拟机，各自看到独立的 `/workspace`、进程和 Python 依赖。第三个会话默认排队。再次提交同一活跃会话会收到冲突。一个任务完成后，该任务的临时容器被移除，另一个会话继续运行。平台收到清理确认后才登记并返回下载链接。下次打开原会话可使用数据盘里的文件，进程和 Python 变量不会保留。

### 运行与管理

- 示例节点同时最多运行 4 台 VM，每台有 2 个 vCPU、4 GiB 内存和 10 GiB 数据盘。每个用户默认可并行 2 个会话并排队 8 个任务。单任务限时 30 分钟，虚拟机空闲 15 分钟关机。调整前核对[节点配额](vm_node.md)与[客户机限制](vm_guest.md)。单节点使用独占的本地调度数据库，同一用户始终路由到同一节点。用户 ID 不可转让或复用。
- 管理员可在「沙箱」查看节点、用户虚拟机、活跃会话及队列，取消指定任务或关闭空闲 VM。VM 模式下关闭原有宿主 Docker 管理入口。由运维管理员在受信环境[离线准备并审核模板](../scripts/vm/README.md)。普通用户没有镜像上传、保存、导出或实例管理权限。
- 任务只装载指定的内置工具和受信任的内置 Skill。工具包括 Python、Shell、文件操作、受限检索和[离线安装 Python 包](vm_packages.md)。受支持的内置 Skill 需通过 `skills.<名称>` 明确选择。用户 VM 不配置网卡，不能直接联网、接触平台模型密钥或挂载 Web 服务器目录。
- 工具策略由管理员配置。需要审批的调用必须通过后台任务发起，仅允许本次批准或拒绝。已有会话授权在强制模式不生效。审批针对智能体调用，允许执行 Python 或 Shell 即允许在该会话内执行任意代码，不能将工具名单当作操作系统权限边界。
- 平台对本次会话的附件核对归属、大小和摘要。每个方向最多传输 64 个文件、总计 32 MiB，还受平台单文件限制。附件仅在本轮的 `attachments/` 目录可用，结果写到其他非隐藏目录才能回传。工作文件保存在该用户的数据盘上，平台只恢复当前会话已有的已登记成果。
- 节点故障、证书失败或资源耗尽时，任务按策略排队或失败。清理结果不明时停止复用该 VM，可能同时中断该用户其他会话，以免重复运行。没有回落到宿主机执行的路径。

升级前应排空旧任务，备份原工作区并确认文件归属。旧共享目录不自动合并到某个会话。当前不提供跨节点自动迁移、项目共享可写盘、在线 VM 模板编辑或任意外网访问。完整目标和上线条件见[设计稿](tool_agent_vm_security.md)。

## 仅限管理员的本地开发模式

仅在单机开发环境中，部署管理员可以同时设置 `TASI_REQUIRE_VM=false` 和 `TASI_ALLOW_LOCAL_EXECUTION=true`，清空所有 `TASI_VM_*` 节点和名单配置，使用回环地址启动。平台在派发工具前核对当前用户的管理员角色，后台任务也按记录的所有者重新检查。普通账号仍不能使用宿主机工具。离线包可通过 `./startup.sh --local-dev webui` 为本次启动声明开发例外。

**开发模式选择「不使用沙箱」时，管理员的 Shell、Python 和文件工具可以直接访问运行 API 的系统。** 请在独立开发机上使用，避免通过反向代理对外提供服务。管理页会明确标记宿主机直接执行。恢复默认策略时移除开发例外并重启全部服务。

以下内容仅适用于本地开发模式的 Docker 容器、Linux bubblewrap 和 macOS Seatbelt 后端。

## 执行范围

- 管理员在「沙箱 → 执行沙箱」统一设置运行环境。所有智能体、工作流工具节点、定时任务和委派任务都使用当前系统策略。智能体配置、历史版本和工具参数均不能覆盖执行模式或工作区范围。要求强制隔离的部署无法关闭沙箱。
- Shell、Python、文件读写/编辑/目录列表在所选后端内部执行。后台 Shell 同样隔离，支持 `shell_output` / `shell_kill`。
- 默认按会话分配工作区；可选用户、用户 × Agent、临时任务范围。Docker 中统一映射成 `/workspace`。Shell 与文件工具使用相对路径，绝对 `/workspace/...` 路径也可用于文件工具。
- 主服务的模型调用、历史、知识库、Skills 文本加载等仍由可信控制平面处理。这是执行工具的系统隔离，不把整个 FastAPI/Agent 调度进程包装成虚拟机。
- 沙箱开启时拒绝在宿主进程导入、执行用户自定义 Python 工具，并拒绝本地 stdio MCP（包括开启前缓存的客户端）。远程 MCP 需独立部署隔离，并受其自身权限控制。Skills 上传时不再向 API 的 Python/npm 环境安装依赖；执行脚本可先通过 `ref_path` 读取，再用文件工具复制进执行目录。
- 不复制用户配置、模型密钥、MCP 环境变量或整个宿主环境到执行目录。后端缺失、权限不足或启动失败直接返回错误，禁止回退宿主执行。

## Docker 模式

安装 API 依赖会包含 Docker SDK，也可单独安装：

```bash
pip install 'docker>=7.1,<8'
docker build -f docker/Dockerfile.sandbox -t tasi-sandbox:latest .
```

示例镜像包含 Python 3.12、uv、基础 Shell、Git、curl。镜像需要提供 `/bin/sh` 和 `python`。每个用户按需创建一个容器，跨智能体、跨会话复用。容器默认无网络，使用只读根文件系统，移除 Linux capabilities，禁止提权，并设置内存、CPU、PID 上限。只挂载当前工作区，不向容器提供 Docker socket、API 配置或宿主根目录。

容器按 API 的宿主 UID/GID 执行；API 以 root 运行时改用 65534，并准备对应的独立执行目录权限。容器内 Python 会优先使用 `/workspace/.venv/bin`。

### Ubuntu 24.04 工具镜像

需要 Python 和 Node.js 时，可选择独立的 [Ubuntu 24.04 镜像](../docker/ubuntu24.04/Dockerfile)。它包含 Python 3.12、pip、venv、Node.js 24、npm、npx、Git、curl、jq、ripgrep、SQLite、压缩工具及 C/C++ 编译工具链。离线安装包默认按目标架构构建和缓存该镜像，也可从项目根目录单独构建。

```bash
docker build -t tasi-sandbox:ubuntu24.04 docker/ubuntu24.04
docker run --rm -i --network none --read-only --cap-drop ALL \
  --security-opt no-new-privileges --tmpfs /tmp:rw,nosuid,nodev,mode=1777 \
  --tmpfs /workspace:rw,nosuid,nodev,exec,uid=65534,gid=65534 \
  tasi-sandbox:ubuntu24.04 /bin/sh < docker/ubuntu24.04/smoke.sh
docker save tasi-sandbox:ubuntu24.04 | gzip -1 > tasi-sandbox-ubuntu24.04.tar.gz
```

默认用户为 `65534:65534`。建议用 `python -m venv .venv` 创建工作区虚拟环境，通过 `.venv/bin/python -m pip` 安装 Python 依赖。Node.js 依赖使用项目本地的 `npm install`。断网运行时需要提前准备离线依赖。

在「Docker 镜像管理」上传导出的镜像包。该通用镜像不含 TASI Agent 的 VM worker。强制虚拟机模式下上传仅保存离线镜像包，运行整轮智能体仍需按[虚拟机模板说明](../scripts/vm/README.md)制作带 worker 的镜像。

### 镜像上传和管理

管理员可上传 `docker save` 的 `.tar`、`.tar.gz` 或 `.tgz` 镜像包。应用校验镜像清单并使用本部署专用的 Docker 标签导入。归档及其解压后的默认大小上限均为 8 GiB，可通过 `TASI_SANDBOX_MAX_IMAGE_BYTES` 调整。上传镜像属于可信管理员操作，应只导入可信来源的镜像。

```bash
docker save -o tasi-sandbox.tar tasi-sandbox:latest
```

「Docker 镜像管理」仅显示本部署上传和从实例保存的镜像。清单存放在 `workspace/.sandbox-control/images.sqlite3`，列表直接读取清单。执行策略按镜像 ID 选用，镜像名称相同也能区分版本。删除操作只移除本部署的标签。已选用或仍有沙箱实例引用的镜像需要先切换策略或移除对应实例。

升级前的登记记录混合了本机镜像和上传镜像。已配置的执行镜像可以继续运行。需纳入新清单的旧镜像请通过镜像包重新上传。

### 保存和导出环境

1. 在目标沙箱的工作区根目录安装依赖。支持 Python 虚拟环境 `.venv`、`pip install --target deps` 以及 `node_modules`。
2. 在「Docker 沙箱实例」找到对应用户，等待任务完成并停止实例。点击「保存为镜像」，确认最近挂载的工作区，输入名称和版本，例如 `report-env:v1`。如果弹窗打开后用户切换了工作区，请刷新列表再保存。
3. 在「Docker 镜像管理」点击「选用」并保存策略，新工作区首次运行时会恢复依赖。已有工作区优先使用原有的依赖目录。
4. 点击「导出 .tar」下载镜像，可在另一个部署的「Docker 镜像管理」中上传，也可用 `docker load -i report-env-v1.tar` 导入。

镜像包含基础镜像及上述依赖目录。会话附件、工作区其他文件和 `.home` 目录均排除在外。放在依赖目录中的自定义文件也可能随镜像分发，分享前请检查内容。

### 实例管理与生命周期

支持创建、启动、停止、删除 TASI 管理的容器。不能通过此接口操作其他业务容器，也不能指定任意宿主挂载、特权模式或宿主网络。管理员可为已有用户创建实例，用户运行工具时也会按需创建。

同一用户的 Docker 命令按队列串行执行，不同用户可并行。每次执行结束后容器停止，避免后台进程延续到下次执行。实例显示 `exited` 属于正常待用状态。管理员再次创建同一用户的实例时复用已有容器。停止和删除实例会保留持久工作区及依赖。修改策略时取消现有沙箱命令并停止旧容器，后续执行按新策略重建。

Linux 上，控制服务在容器停止后切换该用户的挂载目标，启动后验证 `/workspace` 对应本次工作目录。切换会话不会把其他会话目录挂进容器。在直接运行 Windows API 的环境，切换目录时需要替换原有的直接挂载容器，每个用户仍只保留一个实例。

升级后，首次使用时会在新实例启动并验证成功后移除该用户已停止的旧会话容器，原有工作区文件保留。仍在运行的旧实例需要先停止。

## 工作区、排队和文件流转

管理员在沙箱页面选择工作文件的共享范围。这个选项不改变每个用户的容器数量。工具参数不能修改执行身份或选择其他用户的目录。

| 范围 | 目录 | 复用行为 |
| --- | --- | --- |
| `conversation`（默认） | `workspace/<user>/sandbox-workspaces/conversation/<会话哈希>/` | 同一用户的同一会话复用，另开会话隔离 |
| `agent-user` | `workspace/<user>/sandbox-workspaces/agent-user/<Agent 哈希>/` | 同一用户使用同一 Agent 时跨会话复用 |
| `user` | `workspace/<user>/sandbox-workspace/` | 同一用户的所有 Agent、会话共享；兼容旧执行目录 |
| `temporary` | `workspace/<user>/sandbox-workspaces/temporary/<任务哈希>/` | 一次 Agent 运行的多次工具调用共用，后续运行创建新目录 |

临时工作区空闲达到 `idle_minutes` 后清理，排队或执行中的目录不会删除；持久工作区不会自动清理。生成文件的独立副本保留，不随临时工作区删除。直接调用 Python SDK、管理实例及执行验证不带会话身份时，继续使用用户共享目录。

如果希望同一用户的所有会话共用文件和依赖，管理员可以选择 `user`。切换文件范围不会自动合并原有目录。

执行队列使用标准库 SQLite，位于 workspace 根目录的 `.sandbox-control/executions.sqlite3`，无需 Redis。共享同一个本地 workspace 根目录的 API 和子 Agent 进程共同遵守全局并发、每用户并发及工作区互斥限制。队列按最早可执行任务调度，忙碌工作区不会阻塞其他工作区；仅获准执行的任务创建执行线程。此实现用于单机多进程，多服务器部署需要后续接入独立调度服务。

| 配置 | 默认值 | 含义 |
| --- | --- | --- |
| `max_concurrent_jobs` | 4 | 全局正在执行的任务数上限 |
| `max_concurrent_per_user` | 2 | 每用户执行并发上限，Docker 同一用户始终串行 |
| `max_pending_jobs` | 128 | 全局排队与执行任务总数上限 |
| `max_pending_per_user` | 16 | 单个用户的排队与执行任务总数上限 |
| `queue_timeout_seconds` | 300 | 最长排队时间；执行超时从获得执行名额后启动代码时计算 |
| `max_file_mb` | 32 | 单个导入文件或执行产物的大小上限 |

任务状态包括 `queued`、`running`、`completed`、`failed`、`cancelled`、`interrupted`。日志和结果保留 24 小时，可跨 API 进程读取；本进程轮询返回新增输出，跨进程读取返回完整快照。进程退出后的命令不会自动重放；回收时先停止其 Docker 工作区容器。仍存活的原生执行进程继续占用工作区，直到退出后再回收。

上传并关联当前会话的文件，会在执行前自动导入 `attachments/<文件 ID 哈希>/<文件名>`；准确相对路径会写入会话文档上下文。缺失、超大或不能安全导入的附件会使本次任务失败，并提示重新上传。已有工作文件不会被重复导入覆盖。执行前也会为新的临时工作区恢复当前会话已登记的最新产物，Python 变量不会恢复。

每次执行后自动登记新建或修改的常规文件，保存内容哈希、工作区相对路径、任务 ID、类型和大小，并复制到当前用户的 `sandbox-artifacts/`。工具结果返回独立下载链接，聊天工具结果下方显示生成文件入口；旧链接保持对应版本。导入及恢复合计不超过单文件上限的 4 倍；产物扫描同样最多读取该总量、256 个文件、512 个目录。隐藏文件、虚拟环境、`node_modules`、缓存目录、符号链接和硬链接不参与产物登记。新生成的超大文件会报告传输限制错误。

### API 自身运行在 Docker 中

Docker SDK 所连接的引擎必须能访问执行目录的宿主路径。可叠加仓库的显式启用配置：

```bash
export SANDBOX_HOST_WORKSPACE_BASE=/absolute/path/to/tasi_agents/workspace
docker compose -f docker/docker-compose.yml -f docker/docker-compose.sandbox.yml up -d --build
```

该变量必须对应 API `/app/workspace` 的实际宿主挂载。远程引擎需要另行提供同路径存储，当前实现不传输工作区。Docker socket 只授权可信 API 控制平面；镜像和实例管理接口仅管理员可调用。镜像上传代理的请求体上限和超时也需与应用的上传限制匹配。

开发环境部署离线包时，在 Linux 宿主机导入镜像，再使用 `--local-dev --docker-sandbox` 启动 API。脚本会从包内的 `workspace/` 计算宿主机挂载路径。

```bash
docker load -i tasi-sandbox.tar
./startup.sh --local-dev --docker-sandbox api
```

在「沙箱 → 执行沙箱」选择已导入的镜像并保存。若 WebUI 已运行，也可在「Docker 镜像管理」导入镜像。`SANDBOX_DOCKER_ENABLED=true` 仅适用于显式启用的开发例外。挂载 Docker socket 的 API 要求工具在沙箱内执行。缺少本地引擎连接或运行镜像时，保存界面会提示对应的处理方式。

## 原生模式

Linux 安装 bubblewrap >= 0.8，且内核/发行版允许非特权用户命名空间：

```bash
sudo apt-get install bubblewrap libseccomp2
```

使用独立的用户、PID、IPC、UTS、挂载命名空间，禁止嵌套用户命名空间，删除 capabilities。只暴露只读系统运行库、Python 环境以及当前用户可写执行目录；`/tmp`、`/run` 使用私有临时目录。默认使用独立网络命名空间断网。通过系统 libseccomp 生成 BPF 规则，过滤 `socket(AF_UNIX)`、io_uring、跨进程内存访问和命名空间切换等调用。缺失 libseccomp 或规则加载失败时拒绝执行。依赖发行版的 AppArmor/容器安全策略，安装了 bwrap 仍可能启动失败；页面的执行验证会报告实际结果，不会降级执行。

macOS 使用系统 `sandbox-exec`，生成默认拒绝的 Seatbelt 策略，仅允许必要的运行库读取、当前执行目录写入和同沙箱进程操作；默认拒绝网络。此 API 已被 Apple 标记为 deprecated，需在目标 macOS 版本上实测兼容性。

原生模式仅在 Linux/macOS 支持；Windows 请使用 Docker（Linux 容器）。原生后端参考 Codex 的系统权限边界思路，但不是完整复刻：本版提供「全部断网 / 允许联网」，没有域名代理白名单，也未实现 Codex 的完整 seccomp 策略；CPU/内存/PID 配额只用于 Docker。超时、输出限制和进程组清理由执行服务统一处理。

## 在沙箱中安装依赖

常用依赖可提前构建进镜像；临时依赖安装到执行目录。在线下载需由管理员开启联网，离线可使用工作区内的 wheel 包。

```bash
uv venv .venv
uv pip install --python .venv/bin/python pandas openpyxl
python -c "import pandas; print(pandas.__version__)"
```

Docker 和原生 Shell 的 PATH 都优先使用执行目录中的 `.venv/bin`；Python 工具同样使用该环境。禁止向只读系统目录安装软件。镜像更换 Python 版本后，可能需要重建旧 `.venv`。

## API

所有 `/sandbox/*` 接口要求已登录管理员；写请求沿用会话 CSRF 保护。

| 方法 | 路径 | 功能 |
| --- | --- | --- |
| GET | `/sandbox/status` | 策略、平台及后端可用状态 |
| PUT | `/sandbox/settings` | 保存统一执行策略 |
| POST | `/sandbox/probe` | 在已保存的后端运行固定验证命令 |
| GET | `/sandbox/images` | 本部署上传或保存的沙箱镜像 |
| GET | `/sandbox/images/{image_id}/export` | 下载可由 Docker 导入的 tar 文件 |
| POST | `/sandbox/images/upload?filename=image.tar` | 二进制流上传 Docker 镜像 |
| POST | `/sandbox/images/delete` | 删除已纳入管理的镜像 |
| GET/POST | `/sandbox/instances` | 列出/创建实例 |
| POST | `/sandbox/instances/{id}/save-image` | 按 `reference` 指定的名称保存已停止实例的依赖环境 |
| POST | `/sandbox/instances/{id}/{start\|stop\|remove}` | 实例操作 |

用户可通过 `GET /file/sandbox_artifacts?session_id=...` 获取自己会话的产物清单，下载和预览沿用 `/file/download` 与 `/file/render` 的用户归属校验。

配置和镜像管理记录存储在现有系统数据库的 `system:sandbox:*` 命名空间；任务结果与产物登记存储在上述 SQLite 中。API 重启后保留命令结果、容器、工作目录和产物，不自动重启未完成命令。

## 验证

```bash
python -m pytest test/test_sandbox.py test/test_sandbox_api.py test/test_sandbox_workspaces.py -q
```

设置 `TASI_RUN_DOCKER_SANDBOX_TESTS=1` 后，可运行 `python -m pytest test/test_docker_acceptance.py -q -s`，验证离线 wheel 安装与复用、MCP 审批和取消，并输出镜像大小、首次执行耗时及复用执行耗时中位数。计时包含容器启动、执行和清理。MCP 测试使用模拟工具响应，通过真实容器验证文件通道与审批流程。

原生内核测试仅在对应 Linux/macOS 后端可用时执行。Docker 实机测试需要先构建示例镜像，再设置 `TASI_RUN_DOCKER_SANDBOX_TESTS=1`；可用 `TASI_TEST_SANDBOX_IMAGE` 指定其他预装 Python 的镜像。没有引擎时仍可运行其余权限、路径、执行路由和管理 API 单元测试。
