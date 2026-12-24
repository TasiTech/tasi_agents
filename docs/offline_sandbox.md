# TASI Agents 离线安装

本包面向 Linux amd64 和 arm64 专用主机，包含 API、WebUI、执行控制器、执行工作镜像、Kata Containers 4.4.0 官方归档和随包的沙箱镜像。请使用与宿主机架构一致的安装包。清单在 `images/sandbox/manifest.json`。安装时从本地介质加载，无需访问 Docker Hub、GitHub、PyPI 或 npm。模型服务由内网提供。

## 安装前

- 主机需已安装并启动 Docker Engine，使用本机 `/var/run/docker.sock` 和 `/usr/bin/docker`。安装脚本需要 Bash、`/usr/bin/python3`（3.6 或更高版本）、GNU tar、gzip、sha256sum，以及 zstd 命令或系统库 `libzstd.so.1`。容器自带应用运行所需的 Python。
- 预留安装包、解压目录、Docker 镜像和会话数据空间。建议至少 50 GiB 可用磁盘，根据用户数另加工作区容量。
- Kata 模式需要开启硬件虚拟化并加载 KVM，确保 `/dev/kvm` 可用。
- 随包的 `virtiofsd` 1.14.0 需要宿主机支持 `pidfd_open`。安装器直接检查此接口，支持已回移植该接口的发行版内核。上游 Linux 自 5.3 提供此接口。 [virtiofsd 源码](https://virtio-fs.gitlab.io/virtiofsd/doc/src/virtiofsd/util.rs.html#58) · [Linux 手册](https://man7.org/linux/man-pages/man2/pidfd_open.2.html#HISTORY)
- ARM64 的 Kata 通过 KVM 提供宿主 CPU 型号和指令特性。启动仍校验独立的客户机内核、配置的 CPU 核数和内存上限、零交换空间与磁盘统计过滤器。有关 ARM CPU 行为见 [QEMU 文档](https://www.qemu.org/docs/master/system/arm/cpu-features.html)。
- 全新安装会向 `/opt/kata` 写入 TASI 专用的 Kata 默认配置，并在 `/usr/local/bin` 链接 shim。该配置影响本机其他使用 Kata 的容器。已有 Kata 时只检查兼容性。安装器不会替换 Docker 默认运行时或重启 Docker。
- 使用可信介质传输 `.tar.gz` 和旁边的 `.sha256` 文件。核对发布方提供的摘要，在空目录解压。以下示例中的版本名可替换。

```bash
pkg=tasi-agents-api-webui-external-offline-kata-01
sha256sum -c "$pkg.tar.gz.sha256"
tar -xzf "$pkg.tar.gz"
cd "$pkg"
sudo bash ./install.sh
```

## 选择沙箱

默认使用 Kata。普通 Docker 需要显式选择，可用于 Docker 本身可用、但缺少 Kata 所需内核接口的主机。它使用 Docker 的 `runc` 运行时，共享宿主机内核，程序可能读到宿主机统计。每个用户使用独立容器和 Docker 数据卷，会话目录按 UID 和组权限隔离。两种模式共用「Docker 镜像管理」中的归档，可以选择同架构的镜像，也可以将容器保存为镜像。GPU 直通和原生沙箱选项由 Kata 模式提供。

在「执行沙箱 → 运行用户」可以为 Docker（runc）选择普通用户 `agent` 或 `root`。使用 `root` 时任务的 UID 为 0，系统镜像只读，软件依赖可安装到工作区。同一用户的任务按顺序执行，每次结束后回收容器并保留工作区数据卷。支持此选项的安装包需要同时更新执行控制器和工作镜像。

```bash
sudo bash ./install.sh --sandbox docker --http api webui
```

安装和启动都接受 `--sandbox kata` 或 `--sandbox docker`。脚本将选择写入部署目录的 `.env`，下次启动自动沿用。已安装部署需要切换时，等待任务结束，先停止原模式。两种模式分别保存执行设置、容器和会话文件，切回时恢复对应模式的数据。API 账号、聊天记录和知识库继续使用现有工作区。

```bash
sudo bash ./shutdown.sh
sudo bash ./startup.sh --sandbox kata api webui
```

安装时会用所选运行时预检随包沙箱镜像，新部署使用清单中的默认镜像。首次启用 Kata 时可用 `install.sh --sandbox kata --skip-image-load --reuse-workspace` 安装或检查宿主运行时。若所选沙箱无法通过预检，执行控制器会暂停工具。聊天与只读检索可以继续运行。

## 选择访问方式

交互安装时输入 `1` 选 HTTP，输入 `2` 选 HTTPS 并按提示填入 PEM 证书链和私钥文件路径。直接回车沿用之前的协议。首次安装默认 HTTP，API 和 WebUI 默认监听 `0.0.0.0`。无终端时也可显式指定。

```bash
# HTTP，无证书
sudo bash ./install.sh --http

# HTTPS，允许内网访问
sudo bash ./install.sh --https --host 0.0.0.0 \
  --tls-cert /etc/tasi/fullchain.pem --tls-key /etc/tasi/privkey.pem
```

WebUI 默认使用 8501，API 默认使用 10706。在其他机器上用服务器实际 IP 或证书对应的地址访问。可用 `.env` 的 `API_BIND_HOST` 限制 API 的监听地址。HTTP 明文传输登录信息和会话 Cookie，只适合受信网络。HTTPS 要求证书与私钥匹配，使用私有 CA 时需在客户端信任该 CA。

构建会将 `PACKAGE_WEBUI_BIND_HOST=0.0.0.0` 写入 `package.env`。安装和启动都会使用该地址，覆盖从旧部署复制的 `.env` 地址。安装时传入 `--host` 可永久修改发布目录的监听地址。启动时传入 `--host` 或导出 `WEBUI_BIND_HOST` 可临时覆盖。本地开发模式使用回环地址。

选择会在成功启动后保存到本机 `.env`，私钥只读挂载。请保持证书路径可用。HTTPS 检查失败会中止安装。再次安装时 `--http` 会清除旧证书路径并允许 HTTP 会话 Cookie，`--https` 会恢复安全 Cookie。若在外层代理终止 TLS，请将 `.env` 中的 `TASI_COOKIE_SECURE` 设为 `true` 后执行 `sudo bash ./startup.sh`。

## 首次使用和重启

1. 安装器校验介质并导入服务镜像，启动控制器并实际探测所选沙箱。选择 Kata 时也会验证随包沙箱镜像。检查失败时停止安装。
2. 首次安装或在空数据库启动前，可在 `.env` 设置 `DEFAULT_ADMIN_PASSWORD`。用户名由 `DEFAULT_ADMIN_USERNAME` 指定，默认是 `admin`。离线安装时若未填密码，安装器会生成随机密码，保存在 `.bootstrap/admin-password`。如果安装中断，重试会复用已保存的有效初始化密码。已有管理员的密码由数据库保存。不要分发安装后生成的目录。
3. 在“设置”中配置内网模型的接口地址、模型名和凭据。确认 API 容器可达该地址。没有内网模型时无法完成模型问答。需要向量检索等能力时另接入内网服务。
4. 在“执行沙箱”核对运行方式和资源。全新安装使用清单指定的默认镜像，升级保留管理员的选择。默认授权已登录用户，限制账号请编辑 `.env` 中的 `TASI_DOCKER_USERS`。联网、内网访问和 SSH 默认关闭。有宿主机 IPv4 的部署可在页面直接启用联网，再按需打开内网访问或 SSH。开启内网访问时需填写允许的 IP 或网段。控制器在首次启动联网任务时创建部署专用网桥，供出站代理使用。
5. 以后用 `sudo bash ./shutdown.sh` 停止，用 `sudo bash ./startup.sh` 启动。重装可用 `--reuse-workspace --skip-image-load` 复用本版本的工作区和已导入镜像。保留 `.env`、`.execution-deployment-id`、配置、数据、工作区及 Docker 卷。切勿对有用数据运行 `--overwrite-workspace`。

全新安装会生成部署 ID，创建带该 ID 的服务容器、网络、Kata 控制器和数据卷，并使用本次安装包的默认沙箱镜像。同一台主机运行多套部署时，请为每套配置不同的 `API_PORT` 和 `WEBUI_PORT`。跨目录升级同一套部署时，先保留原 `.execution-deployment-id`、配置、工作区和受管卷。

在安装目录执行 `sudo bash ./uninstall.sh`，默认先清理本部署的容器和网络，再删除闲置镜像。`--type containers` 只清理容器和网络，`--type images` 只清理闲置镜像，`--type all` 执行默认的完整清理。用 `./uninstall.sh --help` 查看说明。脚本保留其他容器仍在使用的镜像，以及配置、工作区、日志、Docker 数据卷和离线安装介质。

## 从源码准备新的离线包

在目标架构对应的 Linux 构建机执行 `bash scripts/release/build.sh`。打包脚本需要 Python 3.6 或更高版本。AMD64 和 ARM64 的构建变体默认包含对应架构的 Kata、执行控制器、工作镜像和 Ubuntu 24.04 工具镜像。显式选择 ARM64 的命令如下。每次构建使用新的版本号或输出目录。

```bash
bash ./scripts/release/build.sh --platform arm64 --variant api-webui-external
```

构建机优先使用 `--kata-archive` 指定的文件。默认首次下载并校验后，按目标架构缓存到 `dist/kata-go-static-4.4.0-amd64.tar.zst` 或 `dist/kata-go-static-4.4.0-arm64.tar.zst`。后续构建校验并复用缓存，并发构建共用一次下载，下载中断后可以续传。缓存校验失败时构建会停止，可使用 `--kata-archive` 指定另一份通过校验的官方文件。

Ubuntu 工具镜像包含 Python、Node.js 和命令行工具，随安装包分发，位于包内的 `images/sandbox/`。构建机在 `.tmp/release-cache/sandbox/` 按架构缓存镜像归档。首次使用新路径时，打包脚本会迁移 `dist/` 中旧版生成的同架构默认 Ubuntu 归档。首次无缓存构建需要下载基础镜像和依赖。

可提前缓存 ARM64 官方介质。联网下载或续传时会显示进度条，后续构建校验并复用缓存的归档。

```bash
mkdir -p dist
bash ./scripts/release/install_kata.sh --stage dist --archive-dir dist --platform linux/arm64
```

源码构建可能需要联网下载基础镜像和系统依赖。已有四个同版本的可信 TASI 发布镜像时，可按以下方式复用。

```bash
bash scripts/release/build.sh --version offline-kata-01 \
  --platform amd64 --from-images release-01 \
  --kata-archive /srv/media/kata-go-static-4.4.0-amd64.tar.zst \
  --sandbox-image /srv/media/tasi-sandbox-ubuntu24.04-amd64.tar.gz
```

将占位标签替换为实际标签，或去掉 `--from-images` 从源码构建。复用的工作镜像需支持 SSH，构建会在已有控制器镜像中更新控制器代码。使用 `--from-images` 时可使用同架构的 Ubuntu 工具镜像缓存，也可显式传入 `--sandbox-image` 或 `--sandbox-store /path/to/workspace/.sandbox-control/vm-images`。每份归档须为同架构的 Linux Docker save 单镜像文件。常规打包以 Ubuntu 工具镜像为默认选项，并收录 `dist/tasi-sandbox-*` 中同架构的其他归档。显式指定镜像或镜像库时按指定来源打包，默认选择第一份归档。可用 `--default-sandbox-image` 指定默认归档的完整摘要。快照可能包含个人文件，请先审查再分发。
