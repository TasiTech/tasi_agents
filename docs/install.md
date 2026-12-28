# TASI-AGENTS 安装与部署指南

[返回首页](../README.md) | [English](install_en.md) | [中文](install.md)

本文档说明如何在本地源码环境、Docker 环境和离线安装包环境中运行 TASI-AGENTS。

---

## 1. 前置条件

- 操作系统：Windows、macOS 或 Linux。
- Python：
  - Linux / macOS：Python 3.12 或 3.13。
  - Windows：Python 3.12。
- Node.js LTS 与 npm：用于安装和运行 React WebUI。
- Docker：Linux／WSL 开发脚本、容器部署和离线安装包均需要本机 Docker Engine。
- GPU 驱动：仅在使用本地 MinerU、vLLM embedding/rerank/image-embedding、ASR/TTS 服务时需要。离线包支持 `cuda` 和 `ascend` 两种 vLLM 运行时。

---

## 2. 获取源码

```bash
git clone <repository-url>
cd tasi_agents
```

---

## 常用示例速查

### 示例 1：源码开发环境，一次安装后分别启动后端和 WebUI

适用场景：本地开发、调试前后端、修改 Python/TypeScript 源码。

```bash
./scripts/dev/install_env.sh --sandbox docker
./scripts/dev/run_server.sh
./scripts/dev/run_webui.sh --port 5173
```

`--sandbox docker` 选择 Docker runc。需要 Kata 时在 Linux 执行主机上改用 `--sandbox kata`。安装脚本准备 Python、WebUI、控制器和工作镜像。`run_server.sh` 沿用安装时的选择，先启动并检查控制器，再启动 API。所选运行时未通过隔离检查时，工具执行暂停，问答和只读检索仍可使用。开发 API 默认监听 `127.0.0.1:10706`，WebUI 默认监听 `127.0.0.1:5173`。首次启动前按 [README 的源码开发步骤](../README.md#源码开发)设置管理员密码。

Windows PowerShell：

```powershell
.\scripts\dev\install_env.ps1
.\scripts\dev\run_server.ps1
.\scripts\dev\run_webui.ps1 --port 5173
```

### 示例 2：只用 Docker 启动 API + WebUI，模型和解析服务走外部地址

适用场景：已有外部 LLM、embedding、rerank、MinerU/文档解析、ASR/TTS 服务，只需要部署 TASI-AGENTS API 和 WebUI。

```bash
docker compose -f docker/docker-compose.yml build
docker compose -f docker/docker-compose.yml up -d
```

首次启动前复制 `.env.example` 为 `.env` 并配置 `DEFAULT_ADMIN_PASSWORD`。仅在本机 HTTP 调试时设置 `TASI_COOKIE_SECURE=false`。启动后访问 `http://127.0.0.1:8501`。API 默认使用 `127.0.0.1:10706`。外部模型、知识库和文档解析地址请在 `.env` 或 WebUI 设置页中配置。

需要保留 Word、Excel 和 PPT 版式时，可接入[自托管 ONLYOFFICE 只读预览](onlyoffice.md)。

### 示例 3：Docker 启动 API + WebUI + 本地 MinerU

适用场景：需要容器内自带文档解析能力，但 embedding、rerank、ASR/TTS 仍使用外部服务。

```bash
docker compose -f docker/docker-compose.yml -f docker/docker-compose.mineru.yml up -d
```

说明：API 容器会用 `http://mineru-openai-server:30000` 访问 MinerU；宿主机可用 `http://127.0.0.1:30000` 测试 MinerU 服务。

### 示例 4：Docker 启动完整本地能力

适用场景：希望本地容器同时提供 MinerU、文本 embedding/rerank、图片 embedding、ASR 和 TTS。

```bash
docker compose -f docker/docker-compose.yml -f docker/docker-compose.mineru.yml -f docker/docker-compose.vllm-kb.yml -f docker/docker-compose.vllm-audio.yml up -d
```

说明：该组合需要可用 GPU 和对应驱动；模型、端口、设备号等可通过 `.env.mineru`、`.env.vllm-kb`、`.env.vllm-audio` 调整。

### 示例 5：构建最小离线包

适用场景：目标机器只能离线安装，且目标环境会自行配置外部 MinerU、embedding、rerank、ASR/TTS。

```bash
./scripts/release/build.sh --variant api-webui-external --version 202607091430
```

生成 `dist/tasi-agents-api-webui-external-202607091430.tar.gz`。默认的 Linux amd64 和 arm64 包内包含 API、WebUI、执行控制器、工作镜像、Kata 离线介质及 Ubuntu 24.04 沙箱镜像。

### 示例 6：构建带本地 MinerU 和知识库向量服务的 CUDA 离线包

适用场景：目标机器有 NVIDIA GPU，需要离线部署 API、WebUI、MinerU、embedding/rerank/image-embedding，本地语音仍走外部服务。

```bash
./scripts/release/build.sh --platform x86 --variant api-webui-mineru-embedding-rerank --vllm-runtime cuda --version 202607091430
```

`--platform x86` 构建 `linux/amd64` 镜像。ARM64 沙箱同样随包提供。使用本地推理服务时，选择与目标机器设备和驱动相匹配的运行时。

### 示例 7：构建 Ascend 完整离线包

适用场景：目标机器使用 Ascend/NPU，并希望离线包包含 MinerU、embedding/rerank/image-embedding、ASR/TTS。

```bash
./scripts/release/build.sh --platform arm64 --variant api-webui-mineru-embedding-rerank-asr-tts --vllm-runtime ascend --version 202607091430
```

说明：Ascend 包会使用对应的 Ascend Compose 覆盖文件和 vLLM Ascend 运行时镜像；部署前请确认目标机器驱动、设备文件和基础镜像匹配。

### 示例 8：构建包含 PaddleOCR 离线缓存的 API 镜像

适用场景：目标机器无法联网下载 PaddleOCR/PaddleX 缓存，希望 API 镜像内预置 PaddleOCR server mode 运行所需缓存。

```bash
./scripts/release/build.sh --variant api-webui-external --include-paddleocr-models --paddleocr-warmup-server-url http://127.0.0.1:30080/paddleocr-vl/v1 --paddleocr-warmup-model PaddleOCR-VL-1.6-0.9B
```

说明：构建阶段需要可访问的 PaddleOCR/VLM 预热服务；预热成功后，包内 `package.env` 会记录 `PADDLEOCR_MODELS_INCLUDED=true`。

### 示例 9：目标机器首次安装离线包

适用场景：把 `dist/*.tar.gz` 拷贝到目标机器后首次部署。

```bash
tar -xzf tasi-agents-api-webui-external-202607091430.tar.gz
cd tasi-agents-api-webui-external-202607091430
./install.sh
```

说明：默认会加载 `images/tasi-agents-images.tar`、创建 `.env*` 文件和运行目录，并启动包 profile 中包含的默认服务。

### 示例 10：目标机器复用已有镜像和 workspace

适用场景：同一机器上重复安装、升级验证，已有镜像已加载且希望保留 `./workspace` 数据。

```bash
./install.sh --skip-image-load --workspace-mode reuse
```

说明：脚本会检查本地 Docker 镜像是否齐全，不会覆盖现有 workspace 数据。

### 示例 11：只启动或停止部分离线包服务

适用场景：调试单个服务，或暂时关闭较占资源的本地 vLLM 服务。

```bash
./startup.sh api webui
./startup.sh mineru kb
./shutdown.sh audio
./shutdown.sh kb audio
```

说明：`webui` 会自动带起 `api`；`kb` 代表 `vllm-embedding`、`vllm-rerank`、`vllm-image-embedding`；`audio` 代表 `vllm-asr`、`vllm-tts`。

---

## 3. 安装源码运行环境

Linux / WSL:

```bash
./scripts/dev/install_env.sh --sandbox docker
```

Windows PowerShell:

```powershell
.\scripts\dev\install_env.ps1
```

安装脚本会创建或复用项目根目录下的 `.venv`，安装后端 `requirements.txt`，并在 `src/webui` 下执行前端依赖安装。

补充说明：

- Linux / WSL 脚本优先查找 Python 3.13 或 3.12。缺少时通过系统包管理器或 uv 安装。Kata 安装可复用本地校验过的离线归档。
- Windows 脚本会通过 `py -3.12`、`python3.12` 或常见安装路径查找 Python 3.12；找不到时会尝试通过 `winget` 安装。
- Windows 下 `requirements.txt` 会跳过 MinerU 主包，脚本会随后用 `uv` 单独安装 `mineru[core]`，并在默认源失败时重试阿里云 PyPI 镜像。
- 如需查看脚本参数，可运行 `./scripts/dev/install_env.sh --help` 或 `.\scripts\dev\install_env.ps1 -Help`。

---

## 4. 配置项目

项目已内置基础配置文件：

```bash
${EDITOR:-vi} config/config.yaml
```

常见需要检查的配置：

- `workspace.base_path`：用户工作区根目录。
- `llms`：模型名称、供应商、API Key 和 Base URL。
- `asr` / `tts`：语音能力配置。
- `knowledge_base` / `document`：知识库和文档解析配置。

Docker 和离线包部署还会使用 `.env` 系列文件：

- `.env`：API/WebUI 端口、运行根目录、工作区、日志、外部模型服务等基础环境变量。
- `.env.mineru`：本地 MinerU 服务端口、GPU 设备和 API URL。
- `.env.vllm-kb`：本地 embedding/rerank/image-embedding 服务的模型、端口、设备和 API URL。
- `.env.vllm-audio`：本地 ASR/TTS 服务的模型、端口、设备和 API URL。

离线包脚本会从对应的 `.env*.example` 创建缺失文件，并自动把新增默认键同步到已有 `.env*` 文件中。

---

## 5. 启动源码服务

启动后端 API / WebSocket 服务：

```bash
./scripts/dev/run_server.sh
```

默认参数为：

```text
--host 127.0.0.1 --port 10706 --reload --workers 20
```

可以追加参数覆盖默认值：

```bash
./scripts/dev/run_server.sh --port 18080
./scripts/dev/run_server.sh --host 127.0.0.1 --workers 4
```

启动 WebUI：

```bash
./scripts/dev/run_webui.sh
```

可以把 Vite 参数追加给 WebUI：

```bash
./scripts/dev/run_webui.sh --host 0.0.0.0
./scripts/dev/run_webui.sh --port 8501
```

Windows PowerShell:

```powershell
.\scripts\dev\run_server.ps1
.\scripts\dev\run_webui.ps1
```

PowerShell 版 WebUI 启动脚本会在未显式传入 `--port` 时读取 `.env` 中的 `WEBUI_PORT`。

---

## 6. LibreOffice

Docker API 镜像已内置 headless LibreOffice、常用字体和 `fontconfig`，容器部署和离线安装包不需要宿主机额外安装 LibreOffice，也不需要 Desktop GUI、VNC 或 SSH。

如果直接从源码在宿主机运行并需要 Office 文档转换能力，请自行安装系统 LibreOffice；仓库不再提供外部 LibreOffice 安装脚本。

---

## 7. Docker 部署

在项目根目录执行：

```bash
docker compose -f docker/docker-compose.yml build
docker compose -f docker/docker-compose.yml up -d
```

启用独立 MinerU OpenAI-compatible 服务时，叠加 MinerU Compose 文件：

```bash
docker compose -f docker/docker-compose.yml -f docker/docker-compose.mineru.yml up -d
```

如需同时启用本地 vLLM embedding/rerank/image-embedding，继续叠加：

```bash
docker compose -f docker/docker-compose.yml -f docker/docker-compose.mineru.yml -f docker/docker-compose.vllm-kb.yml up -d
```

如需再启用本地 vLLM ASR/TTS，继续叠加：

```bash
docker compose -f docker/docker-compose.yml -f docker/docker-compose.mineru.yml -f docker/docker-compose.vllm-kb.yml -f docker/docker-compose.vllm-audio.yml up -d
```

API 容器会通过 `http://mineru-openai-server:30000` 访问本地 MinerU。宿主机或外部机器直接调用 MinerU 时，使用：

```bash
mineru -p <input_path> -o <output_path> -b vlm-http-client -u http://<server_ip>:30000
```

停止服务：

```bash
docker compose -f docker/docker-compose.yml down
```

---

## 8. 构建离线安装包

Linux amd64 和 arm64 的变体默认包含 Kata 安装脚本、已校验的 Kata 离线归档、控制器、工作镜像及对应架构的 Ubuntu 24.04 沙箱镜像。目标机运行 `sudo bash ./install.sh` 可选择 HTTP 或 HTTPS，也可传入 `--sandbox docker` 使用普通 Docker。额外镜像、缓存和目标机要求见 [离线安装指南](offline_sandbox.md)。

基本用法：

```bash
./scripts/release/build.sh
./scripts/release/build.sh 202607091430
./scripts/release/build.sh --version 202607091430
```

常用构建示例：

```bash
./scripts/release/build.sh --variant api-webui-external 202607091430
./scripts/release/build.sh --variant api-webui-mineru --version 202607091430
./scripts/release/build.sh --platform x86 --variant api-webui-external
./scripts/release/build.sh --platform arm64 --variant api-webui-external
./scripts/release/build.sh --variant api-webui-mineru-embedding-rerank --vllm-runtime cuda
./scripts/release/build.sh --platform arm64 --variant api-webui-mineru-embedding-rerank-asr-tts --vllm-runtime ascend
```

`--variant` 可选值为：

- `api-webui-external`：打包 API、WebUI 和默认执行环境，MinerU、embedding、rerank、ASR、TTS 外部配置。
- `api-webui-mineru`：打包 API、WebUI、本地 MinerU，其余能力外部配置。
- `api-webui-mineru-embedding-rerank`：打包 API、WebUI、MinerU、本地 embedding/rerank/image-embedding，ASR/TTS 外部配置。
- `api-webui-mineru-embedding-rerank-asr-tts`：打包 API、WebUI、MinerU、本地 embedding/rerank/image-embedding/ASR/TTS。

兼容旧别名仍可使用：`base`、`mineru`、`mineru-vllm-kb`、`mineru-vllm-full`。

常用构建参数：

- `--output-dir DIR`：输出目录，默认 `dist`。
- `--platform PLATFORM`：Docker 构建平台，支持 `x86`/`amd64`、`arm`/`arm64` 或完整平台名如 `linux/amd64`。
- `--docker-build-network NETWORK`：Docker build 阶段网络模式，默认读取 `DOCKER_BUILD_NETWORK`，否则为 `host`。
- `--api-base-image IMAGE`、`--web-node-image IMAGE`：API/WebUI 构建基础镜像。
- `--pip-index-url URL`、`--apt-mirror URL|PRESET`：Python 与 apt 镜像源。`--apt-mirror` 支持 `aliyun`、`aliyun-ecs`、`tuna`、`none`。
- `--vllm-runtime cuda|ascend`：本地 MinerU/vLLM 服务运行时，默认 `cuda`。
- `--vllm-base-image IMAGE`、`--vllm-image IMAGE`：CUDA vLLM 基础镜像与最终运行时镜像。
- `--vllm-ascend-base-image IMAGE`、`--vllm-ascend-image IMAGE`、`--vllm-ascend-shm-size SIZE`：Ascend vLLM 镜像和共享内存配置。
- `--embedding-model MODEL`、`--rerank-model MODEL`、`--vllm-image-embedding-model MODEL`、`--image-embedding-dim DIM`：本地知识库相关模型配置。
- `--vllm-asr-model MODEL`、`--vllm-tts-model MODEL`：本地语音模型配置。
- `--include-paddleocr-models`：在 API 镜像构建阶段预热 PaddleOCR/PaddleX 模型缓存，生成可离线使用的 PaddleOCR server mode 镜像。
- `--paddleocr-warmup-server-url URL`、`--paddleocr-warmup-model MODEL`、`--paddleocr-warmup-input PATH`、`--paddleocr-cache-home PATH`：PaddleOCR 预热所需服务、模型、输入文件和缓存目录。

安装包会生成到：

```text
dist/tasi-agents-<package-composition>-<version>.tar.gz
```

---

## 9. 安装和管理离线包

在目标机器上解压并安装：

```bash
tar -xzf tasi-agents-api-webui-external-202607091430.tar.gz
cd tasi-agents-api-webui-external-202607091430
./install.sh
```

`install.sh` 会：

1. 从 `.env*.example` 创建缺失的 `.env*` 文件。
2. 将 example 文件中新增的默认键同步到已有 `.env*` 文件。
3. 创建 `config`、`data`、`log` 和 `workspace` 目录。
4. 默认加载 `images/tasi-agents-images.tar`。
5. 启动选中的服务；如果 Docker Compose 不可用或执行失败，会回退到原生 Docker CLI。

安装选项：

```bash
./install.sh --skip-image-load
./install.sh --workspace-mode reuse
./install.sh --workspace-mode overwrite
./install.sh --vllm-runtime ascend
```

- `--skip-image-load`：跳过镜像加载，脚本会检查目标机器上是否已有所需镜像。
- `--workspace-mode prompt|reuse|overwrite`：当 `./workspace` 已存在且非空时，选择询问、复用或覆盖。非交互安装默认复用；也可使用 `--reuse-workspace` 或 `--overwrite-workspace`。
- `--vllm-runtime cuda|ascend`：覆盖本地 vLLM 服务运行时。通常 `build.sh` 已把运行时记录在 `package.env`，安装时不需要再传。

服务和分组：

- `all`：当前包 profile 中包含的全部服务；不传服务时为默认值。
- `api`：后端 API / WebSocket 服务。
- `webui`：React WebUI；启动 `webui` 时也会启动 `api`。
- `mineru` 或 `mineru-openai-server`：本地 MinerU OpenAI-compatible 服务。
- `kb`：`vllm-embedding`、`vllm-rerank`、`vllm-image-embedding`。
- `audio`：`vllm-asr`、`vllm-tts`。
- 也可以直接指定单个 vLLM 服务：`vllm-embedding`、`vllm-rerank`、`vllm-image-embedding`、`vllm-asr`、`vllm-tts`。

示例：

```bash
./install.sh
./install.sh --skip-image-load
./install.sh api
./install.sh webui
./install.sh mineru kb
./install.sh --workspace-mode reuse webui api
```

安装后可使用：

```bash
./startup.sh
./shutdown.sh
./uninstall.sh
```

`startup.sh` 和 `shutdown.sh` 支持同样的服务/分组选项，并支持 `--vllm-runtime cuda|ascend`：

```bash
./startup.sh api webui
./startup.sh mineru kb
./shutdown.sh webui
./shutdown.sh kb audio
```

以下命令将离线包的 WebUI 对外开放，并在原有端口上启用 HTTPS。

```bash
./startup.sh --host 0.0.0.0 \
  --tls-cert /etc/tasi/fullchain.pem --tls-key /etc/tasi/privkey.pem \
  --allow-registration webui
```

启动后用证书中列出的域名或 IP 访问 `https://<域名或IP>:8501/`。自定义端口使用 `WEBUI_PORT`。`--host` 设置 WebUI 的宿主机绑定地址，API 通过同域 `/api/` 访问。使用 PEM 证书链和无需口令的 PEM 私钥，相对路径以离线包目录为准。使用私有 CA 时，用户需要先信任其公开根证书。

`--allow-registration` 为本次启动开启自助注册。管理员在 **设置 → 用户列表 → 添加手机号** 中加入手机号后，该号码才可注册。要让以后不带参数的启动或首次安装也使用同样设置，可在包内 `.env` 设置 `WEBUI_BIND_HOST`、`WEBUI_TLS_CERT`、`WEBUI_TLS_KEY` 和 `TASI_ALLOW_REGISTRATION=true`。启动参数覆盖对应的 `.env` 设置。

`uninstall.sh` 默认清理本部署的容器、网络和闲置镜像。使用 `--type containers` 或 `--type images` 可选择清理范围。配置、工作区、日志、数据和 Docker 数据卷由脚本保留。
