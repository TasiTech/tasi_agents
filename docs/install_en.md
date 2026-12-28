# TASI-AGENTS Installation and Deployment Guide

[Back to Home](../README_EN.md) | [English](install_en.md) | [中文](install.md)

This guide explains how to run TASI-AGENTS from source, Docker, or the offline installation package.

---

## 1. Prerequisites

- OS: Windows, macOS, or Linux.
- Python:
  - Linux / macOS: Python 3.12 or 3.13.
  - Windows: Python 3.12.
- Node.js LTS with npm: required for installing and running the React WebUI.
- Docker: a local Docker Engine is required for the Linux/WSL developer scripts, container deployments, and offline packages.
- GPU driver: required only when using local MinerU, vLLM embedding/rerank/image-embedding, or ASR/TTS services. Offline packages support `cuda` and `ascend` vLLM runtimes.

---

## 2. Clone the Repository

```bash
git clone <repository-url>
cd tasi_agents
```

---

## Common Examples

### Example 1: Source development, install once and start backend/WebUI separately

Use this for local development, frontend/backend debugging, and source-code changes.

```bash
./scripts/dev/install_env.sh --sandbox docker
./scripts/dev/run_server.sh
./scripts/dev/run_webui.sh --port 5173
```

`--sandbox docker` selects Docker runc. Use `--sandbox kata` on a Linux host with Kata support. The installer prepares Python, WebUI dependencies, and both execution images. The backend launcher reuses the installed selection and starts the execution controller before the API. A failed runtime isolation check pauses tools and keeps chat and read-only retrieval available. The API defaults to `127.0.0.1:10706` and the WebUI to `127.0.0.1:5173`. Follow the [README development steps](../README_EN.md#development) to set the first administrator password.

Windows PowerShell:

```powershell
.\scripts\dev\install_env.ps1
.\scripts\dev\run_server.ps1
.\scripts\dev\run_webui.ps1 --port 5173
```

### Example 2: Docker API + WebUI only, with external model/parser services

Use this when LLM, embedding, rerank, MinerU/document parsing, ASR, and TTS services are already available externally.

```bash
docker compose -f docker/docker-compose.yml build
docker compose -f docker/docker-compose.yml up -d
```

Before the first startup, copy `.env.example` to `.env` and set `DEFAULT_ADMIN_PASSWORD`. Set `TASI_COOKIE_SECURE=false` only for local HTTP testing. Open the WebUI at `http://127.0.0.1:8501`. The API defaults to `127.0.0.1:10706`. Configure external model, KB, and parser endpoints in `.env` or the WebUI Settings page.

### Example 3: Docker API + WebUI + local MinerU

Use this when you want container-provided document parsing while embedding, rerank, ASR, and TTS remain external.

```bash
docker compose -f docker/docker-compose.yml -f docker/docker-compose.mineru.yml up -d
```

Explanation: the API container calls MinerU at `http://mineru-openai-server:30000`; from the host, test MinerU through `http://127.0.0.1:30000`.

### Example 4: Docker with all local optional services

Use this when local containers should provide MinerU, text embedding/rerank, image embedding, ASR, and TTS.

```bash
docker compose -f docker/docker-compose.yml -f docker/docker-compose.mineru.yml -f docker/docker-compose.vllm-kb.yml -f docker/docker-compose.vllm-audio.yml up -d
```

Explanation: this setup requires a working GPU and driver stack. Adjust models, ports, and device IDs in `.env.mineru`, `.env.vllm-kb`, and `.env.vllm-audio`.

### Example 5: Build the smallest offline package

Use this when the target host installs offline but will configure MinerU, embedding, rerank, ASR, and TTS as external services.

```bash
./scripts/release/build.sh --variant api-webui-external --version 202607091430
```

Explanation: this creates `dist/tasi-agents-api-webui-external-202607091430.tar.gz` with API, WebUI, controller and worker images, the Kata installer and the verified offline archive.

### Example 6: Build a CUDA offline package with local MinerU and KB vector services

Use this when the target host has an NVIDIA GPU and should run API, WebUI, MinerU, embedding/rerank/image-embedding locally, while speech remains external.

```bash
./scripts/release/build.sh --platform x86 --variant api-webui-mineru-embedding-rerank --vllm-runtime cuda --version 202607091430
```

`--platform x86` builds `linux/amd64` images. The ARM64 package also includes the sandbox. For local inference, choose the runtime that matches the target hardware and drivers.

### Example 7: Build a full Ascend offline package

Use this for Ascend/NPU targets when the offline package should include MinerU, embedding/rerank/image-embedding, ASR, and TTS.

```bash
./scripts/release/build.sh --platform arm64 --variant api-webui-mineru-embedding-rerank-asr-tts --vllm-runtime ascend --version 202607091430
```

Explanation: Ascend packages use the Ascend Compose overlays and vLLM Ascend runtime image. Before deployment, confirm the target host driver, device files, and base image match.

### Example 8: Build an API image with offline PaddleOCR cache

Use this when the target host cannot download PaddleOCR/PaddleX caches and the API image should include the cache needed for PaddleOCR server mode.

```bash
./scripts/release/build.sh --variant api-webui-external --include-paddleocr-models --paddleocr-warmup-server-url http://127.0.0.1:30080/paddleocr-vl/v1 --paddleocr-warmup-model PaddleOCR-VL-1.6-0.9B
```

Explanation: the build host must be able to reach the PaddleOCR/VLM warmup service. After a successful warmup, `package.env` records `PADDLEOCR_MODELS_INCLUDED=true`.

### Example 9: First offline-package install on a target host

Use this after copying `dist/*.tar.gz` to the target host.

```bash
tar -xzf tasi-agents-api-webui-external-202607091430.tar.gz
cd tasi-agents-api-webui-external-202607091430
./install.sh
```

Explanation: by default, the script loads `images/tasi-agents-images.tar`, creates `.env*` files and runtime directories, and starts the default services included in the package profile.

### Example 10: Reuse existing images and workspace on the target host

Use this for repeated installs or upgrade checks when images are already loaded and `./workspace` data should be preserved.

```bash
./install.sh --skip-image-load --workspace-mode reuse
```

Explanation: the script verifies required Docker images and leaves existing workspace data intact.

### Example 11: Start or stop only part of an offline package

Use this to debug a single service or temporarily stop resource-heavy local vLLM services.

```bash
./startup.sh api webui
./startup.sh mineru kb
./shutdown.sh audio
./shutdown.sh kb audio
```

The following command publishes the offline WebUI and serves HTTPS on its existing port.

```bash
./startup.sh --host 0.0.0.0 \
  --tls-cert /etc/tasi/fullchain.pem --tls-key /etc/tasi/privkey.pem \
  --allow-registration webui
```

Open `https://<hostname-or-IP>:8501/` using a name or IP listed in the certificate. Use `WEBUI_PORT` to change the port. `--host` controls the WebUI's host bind address. Browsers use the same-origin `/api/` proxy. Supply a PEM certificate chain and a PEM private key that requires no passphrase. Relative paths are resolved from the offline package directory. For a private CA, users must trust its public root certificate.

`--allow-registration` enables self-registration for this start. An administrator must first add each phone number under **Settings → Users → Add Phone**. To apply the same configuration during installation or later starts without flags, set `WEBUI_BIND_HOST`, `WEBUI_TLS_CERT`, `WEBUI_TLS_KEY`, and `TASI_ALLOW_REGISTRATION=true` in the package's `.env`. Startup flags override the corresponding `.env` values.

Explanation: `webui` also starts `api`; `kb` expands to `vllm-embedding`, `vllm-rerank`, and `vllm-image-embedding`; `audio` expands to `vllm-asr` and `vllm-tts`.

---

## 3. Install the Source Runtime Environment

Linux / WSL:

```bash
./scripts/dev/install_env.sh --sandbox docker
```

Windows PowerShell:

```powershell
.\scripts\dev\install_env.ps1
```

The installer creates or reuses `.venv` under the repository root, installs backend dependencies from `requirements.txt`, and installs frontend dependencies under `src/webui`.

Additional notes:

- The Linux / WSL script looks for Python 3.13 or 3.12 first. It can install Python through a supported package manager or uv. Kata setup reuses a verified local archive when available.
- The Windows script looks for Python 3.12 through `py -3.12`, `python3.12`, and common install paths. If it is missing, the script tries to install Python 3.12 with `winget`.
- On Windows, `requirements.txt` skips the main MinerU package to keep the normal pip install stable. The script then installs `mineru[core]` separately with `uv`, retrying once with the Aliyun PyPI mirror if the default index cannot resolve MinerU.
- To inspect script options, run `./scripts/dev/install_env.sh --help` or `.\scripts\dev\install_env.ps1 -Help`.

---

## 4. Configure the Project

The repository includes the base runtime config:

```bash
${EDITOR:-vi} config/config.yaml
```

Common sections to review:

- `workspace.base_path`: per-user workspace root.
- `llms`: model name, provider, API key, and base URL.
- `asr` / `tts`: speech capability settings.
- `knowledge_base` / `document`: knowledge-base and document parsing settings.

Docker and offline packages also use `.env` files:

- `.env`: API/WebUI ports, runtime root, workspace, logging, and external model-service settings.
- `.env.mineru`: local MinerU service port, GPU device, and API URL.
- `.env.vllm-kb`: local embedding/rerank/image-embedding models, ports, devices, and API URLs.
- `.env.vllm-audio`: local ASR/TTS models, ports, devices, and API URLs.

Offline package scripts create missing `.env*` files from their matching `.env*.example` files and synchronize newly added default keys into existing `.env*` files.

---

## 5. Start from Source

Start the backend API / WebSocket service:

```bash
./scripts/dev/run_server.sh
```

Default app arguments:

```text
--host 127.0.0.1 --port 10706 --reload --workers 20
```

Append arguments to override defaults:

```bash
./scripts/dev/run_server.sh --port 18080
./scripts/dev/run_server.sh --host 127.0.0.1 --workers 4
```

Start the WebUI:

```bash
./scripts/dev/run_webui.sh
```

Append Vite arguments as needed:

```bash
./scripts/dev/run_webui.sh --host 0.0.0.0
./scripts/dev/run_webui.sh --port 8501
```

Windows PowerShell:

```powershell
.\scripts\dev\run_server.ps1
.\scripts\dev\run_webui.ps1
```

The PowerShell WebUI script reads `WEBUI_PORT` from `.env` when `--port` is not passed explicitly.

---

## 6. LibreOffice

The Docker API image includes headless LibreOffice, common fonts, and `fontconfig`. Container deployment and offline packages do not require LibreOffice on the host, and they do not need Desktop GUI, VNC, or SSH.

If you run directly from source on the host and need Office document conversion, install system LibreOffice manually. The repository no longer provides an external LibreOffice installation script.

---

## 7. Docker Deployment

Run from the repository root:

```bash
docker compose -f docker/docker-compose.yml build
docker compose -f docker/docker-compose.yml up -d
```

To enable the standalone MinerU OpenAI-compatible service, add the MinerU Compose file:

```bash
docker compose -f docker/docker-compose.yml -f docker/docker-compose.mineru.yml up -d
```

To also enable local vLLM embedding/rerank/image-embedding services, add:

```bash
docker compose -f docker/docker-compose.yml -f docker/docker-compose.mineru.yml -f docker/docker-compose.vllm-kb.yml up -d
```

To also enable local vLLM ASR/TTS services, add:

```bash
docker compose -f docker/docker-compose.yml -f docker/docker-compose.mineru.yml -f docker/docker-compose.vllm-kb.yml -f docker/docker-compose.vllm-audio.yml up -d
```

The API container calls local MinerU through `http://mineru-openai-server:30000`. From the host or another machine, call MinerU with:

```bash
mineru -p <input_path> -o <output_path> -b vlm-http-client -u http://<server_ip>:30000
```

Stop services:

```bash
docker compose -f docker/docker-compose.yml down
```

---

## 8. Build an Offline Package

Linux amd64 and arm64 variants bundle the Kata installer, verified offline archive, execution images, and an Ubuntu 24.04 sandbox image for the target architecture by default. The installer supports HTTP or HTTPS and accepts `--sandbox docker` for runc. See the [offline installation guide](offline_sandbox.md) for host requirements and cache or image options.

Basic usage:

```bash
./scripts/release/build.sh
./scripts/release/build.sh 202607091430
./scripts/release/build.sh --version 202607091430
```

Common build examples:

```bash
./scripts/release/build.sh --variant api-webui-external 202607091430
./scripts/release/build.sh --variant api-webui-mineru --version 202607091430
./scripts/release/build.sh --platform x86 --variant api-webui-external
./scripts/release/build.sh --platform arm64 --variant api-webui-external
./scripts/release/build.sh --variant api-webui-mineru-embedding-rerank --vllm-runtime cuda
./scripts/release/build.sh --platform arm64 --variant api-webui-mineru-embedding-rerank-asr-tts --vllm-runtime ascend
```

Allowed `--variant` values are:

- `api-webui-external`: package the API, WebUI and default execution environment. Configure MinerU, embedding, rerank, ASR, and TTS externally.
- `api-webui-mineru`: package API, WebUI, and local MinerU; configure the other capabilities externally.
- `api-webui-mineru-embedding-rerank`: package API, WebUI, MinerU, and local embedding/rerank/image-embedding; configure ASR/TTS externally.
- `api-webui-mineru-embedding-rerank-asr-tts`: package API, WebUI, MinerU, and local embedding/rerank/image-embedding/ASR/TTS.

Legacy compatibility aliases are still accepted: `base`, `mineru`, `mineru-vllm-kb`, and `mineru-vllm-full`.

Common build options:

- `--output-dir DIR`: output directory. Defaults to `dist`.
- `--platform PLATFORM`: Docker build platform. Supports `x86`/`amd64`, `arm`/`arm64`, or full platform strings such as `linux/amd64`.
- `--docker-build-network NETWORK`: Docker build network mode. Defaults to `DOCKER_BUILD_NETWORK`, otherwise `host`.
- `--api-base-image IMAGE`, `--web-node-image IMAGE`: API/WebUI base images.
- `--pip-index-url URL`, `--apt-mirror URL|PRESET`: Python and apt mirrors. `--apt-mirror` supports `aliyun`, `aliyun-ecs`, `tuna`, and `none`.
- `--vllm-runtime cuda|ascend`: runtime for local MinerU/vLLM services. Defaults to `cuda`.
- `--vllm-base-image IMAGE`, `--vllm-image IMAGE`: CUDA vLLM base image and final runtime image.
- `--vllm-ascend-base-image IMAGE`, `--vllm-ascend-image IMAGE`, `--vllm-ascend-shm-size SIZE`: Ascend vLLM image and shared-memory settings.
- `--embedding-model MODEL`, `--rerank-model MODEL`, `--vllm-image-embedding-model MODEL`, `--image-embedding-dim DIM`: local knowledge-base model settings.
- `--vllm-asr-model MODEL`, `--vllm-tts-model MODEL`: local speech model settings.
- `--include-paddleocr-models`: warm PaddleOCR/PaddleX model caches during the API image build so the resulting API image can use offline PaddleOCR server mode.
- `--paddleocr-warmup-server-url URL`, `--paddleocr-warmup-model MODEL`, `--paddleocr-warmup-input PATH`, `--paddleocr-cache-home PATH`: service, model, input file, and cache location for PaddleOCR warmup.

The package is written to:

```text
dist/tasi-agents-<package-composition>-<version>.tar.gz
```

---

## 9. Install and Manage an Offline Package

On the target host:

```bash
tar -xzf tasi-agents-api-webui-external-202607091430.tar.gz
cd tasi-agents-api-webui-external-202607091430
./install.sh
```

`install.sh` does the following:

1. Creates missing `.env*` files from `.env*.example`.
2. Synchronizes new default keys from example files into existing `.env*` files.
3. Creates `config`, `data`, `log`, and `workspace` directories.
4. Loads `images/tasi-agents-images.tar` by default.
5. Starts selected services. If Docker Compose is unavailable or fails, it falls back to native Docker CLI commands.

Install options:

```bash
./install.sh --skip-image-load
./install.sh --workspace-mode reuse
./install.sh --workspace-mode overwrite
./install.sh --vllm-runtime ascend
```

- `--skip-image-load`: skip loading the image tar. The script verifies that required images already exist locally.
- `--workspace-mode prompt|reuse|overwrite`: choose what to do when `./workspace` already exists and is not empty. Non-interactive installs reuse existing data by default. You can also use `--reuse-workspace` or `--overwrite-workspace`.
- `--vllm-runtime cuda|ascend`: override the local vLLM service runtime. Usually `build.sh` has already recorded this in `package.env`, so this is not needed during install.

Services and groups:

- `all`: every service included in the package profile. This is the default when no service is passed.
- `api`: backend API/WebSocket service.
- `webui`: React WebUI. Starting `webui` also starts `api`.
- `mineru` or `mineru-openai-server`: local MinerU OpenAI-compatible service.
- `kb`: `vllm-embedding`, `vllm-rerank`, and `vllm-image-embedding`.
- `audio`: `vllm-asr` and `vllm-tts`.
- Individual vLLM services can also be selected directly: `vllm-embedding`, `vllm-rerank`, `vllm-image-embedding`, `vllm-asr`, `vllm-tts`.

Examples:

```bash
./install.sh
./install.sh --skip-image-load
./install.sh api
./install.sh webui
./install.sh mineru kb
```

After installation:

```bash
./startup.sh
./shutdown.sh
./uninstall.sh
```

`startup.sh` and `shutdown.sh` support the same service/group arguments and `--vllm-runtime cuda|ascend`:

```bash
./startup.sh api webui
./startup.sh mineru kb
./shutdown.sh webui
./shutdown.sh kb audio
```

`uninstall.sh` removes this deployment's containers, networks, and unused images by default. Select `--type containers` or `--type images` to limit cleanup. It preserves configuration, workspace data, logs, and Docker volumes.
