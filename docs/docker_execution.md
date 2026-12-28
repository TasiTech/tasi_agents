# Docker 执行沙箱

适用于装有 Kata Containers 的 Linux amd64 和 arm64 Docker 主机。Docker 负责容器生命周期，用户工作容器强制使用 `--runtime=io.containerd.kata.v2 --cgroupns=private`。独立 KVM 节点部署仍可使用，两种部署的资源设置分别保存。

随包部署默认使用 Kata。管理员可在安装或启动时通过 `--sandbox docker` 显式选择普通 Docker。该模式固定使用 `runc`，与宿主机共享内核，并按用户分配独立容器。执行控制器通过专用套接字接单。管理员可在执行设置中选择普通用户或 root。两种模式共用镜像归档，运行时设置与用户容器数据卷按模式分别保存。安装和切换步骤见 [离线安装](offline_sandbox.md#选择沙箱)。

## 在 Docker 宿主机安装 Kata

Linux amd64 和 arm64 部署包的根目录默认提供 `install_kata.sh` 和对应架构的已校验归档。源码目录中的对应文件为 `scripts/release/install_kata.sh`。完整离线包的 `install.sh` 会在首次安装时自动使用包内归档，已有 Kata 时仅检查。`startup.sh` 用于启动已安装的服务。运行需要可用的 `/dev/kvm`、本地 Docker Engine、`/usr/bin/python3`（3.6 或更高版本）、GNU tar 和 zstd 命令或 `libzstd.so.1`。安装脚本在 Docker 宿主机上由管理员执行。

**首次安装在专用于 TASI 的主机上**，先按通常流程启动带沙箱的 TASI 部署包，让控制器和工作镜像就位。然后在部署包目录执行以下命令。Ubuntu 缺少依赖时才需要第一行。

```bash
sudo apt-get install -y python3 tar zstd curl ca-certificates
sudo bash ./install_kata.sh --tasi-profile --restart-controller
```

脚本使用 [Kata 4.4.0 官方发行包](https://github.com/kata-containers/kata-containers/releases/tag/4.4.0) 中对应架构的 Go 运行时和 QEMU。AMD64 归档约 1.35 GB，ARM64 归档约 634 MB。下载或复制完成后先核对固定的 SHA-256，再解压到临时目录。完整离线包同时附带已校验的官方归档。离线安装可将对应架构的归档放到脚本同目录，或用 `--archive` 指定文件。请给 `/opt` 预留归档和解压所需的空间。

安装路径为 `/opt/kata`，脚本在 `/usr/local/bin` 创建 `containerd-shim-kata-v2` 链接，供 [Docker 按名称启动运行时](https://docs.docker.com/engine/daemon/alternative-runtimes/) 使用。请确保 containerd 的 PATH 包含此目录。脚本不改 Docker 默认运行时、不重启 Docker。

`--tasi-profile` 只适用于首次安装。它将这台主机的 **Kata 默认配置** 设为 TASI 专用配置，会影响其他使用同一 Kata 运行时的容器。该配置保留原始 QEMU 和模板，按静态配额设置客户机内核的 CPU 和内存上限。AMD64 选择虚拟 CPU 型号。ARM64 通过 KVM 使用 `host` CPU，客户机可见宿主 CPU 型号和指令特性。两者都检查独立的客户机内核及实际资源上限。已有 Kata 的共享主机应先执行兼容性检查。ARM KVM 的 CPU 模式见 [QEMU 文档](https://www.qemu.org/docs/master/system/arm/cpu-features.html)。

**已有 Kata 的主机** 可先单独验收。脚本保留现有安装。只检查时不会安装或重启服务，有控制器时会运行一次无网络、无用户卷的临时工作容器。

```bash
sudo bash ./install_kata.sh --check
```

没有运行中的控制器时只能完成 Kata 主机检查。控制器已启动时，脚本检查镜像架构、独立内核、默认 2 核和 4096 MiB 配额、零交换空间及磁盘统计过滤器。AMD64 同时检查虚拟 CPU 型号。若临时虚拟机通过但控制器仍暂停，执行 `sudo bash ./install_kata.sh --restart-controller`。仅当控制器仍为同一实例、暂停接单且没有排队或运行中的任务时才会重启它，然后复查就绪状态。失败时检查 `docker logs --tail 30 tasi-execution-controller`，按提示排查 KVM、运行时路径和客户机配置。

## Kata 启动前检查

1. 在执行主机配置 [Docker 的 Kata 运行时](https://docs.docker.com/engine/daemon/alternative-runtimes/)，确保 Docker 能直接启动指定的 shim。使用独立客户机内核和与配额匹配的虚拟机规格，宿主设备仅可按管理员配置的受管设备策略分配。
2. 同步更新 API、控制器、工作镜像和启动脚本。控制器及工作镜像必须带有 `io.tasi.isolation=kata-v1`。升级前排空任务并停用旧控制器，保留部署标识、状态卷和用户数据卷。新版 API 只连接 `/run/tasi-execution/kata-v1.sock`，不复用旧套接字。旧版已选的上传镜像需要基于新工作镜像重新验证。
3. 控制器启动时用默认资源引导一次临时虚拟机，检查独立的内核启动标识、指定的处理器数量、不超过分配量的客户机内存、零交换空间及可用的磁盘统计过滤器。AMD64 额外比对虚拟 CPU 型号。预检失败时 `instances` 返回 `isolation_ready=false`，控制器拒绝工具和镜像预检，Web 服务仍可提供纯问答和只读检索。
4. 每个用户容器启动后，在转发任务前再次验证其实际规格与内核。运行中不得与其他用户共享同一个内核启动标识。容器被外部重启时拒绝复用。运行时、镜像或校验失败均不会切换到普通容器或本机执行。

启动检查用于发现部署配置错误。宿主机、Docker 守护进程、控制器、虚拟机运行时及管理员审核的镜像属于受信任的基础设施。检查不能代替对这些组件的管理和更新。

## 运行方式

新部署的控制器和卷分别命名为 `tasi-execution-controller-<部署ID>`、`tasi-execution-link-<部署ID>` 和 `tasi-execution-state-<部署ID>`。已有部署通过其 ID 继续使用自己持有的卷。API 经连接卷中的 Unix 套接字派发整轮任务。API 只读挂载此卷，套接字只允许 root 连接。控制器独占 Docker 管理接口，使用固定工作镜像、容器参数和受管卷。控制器需要与宿主机 Docker 管理员相同的信任级别。务必审核控制器源码和依赖，禁止向外发布套接字，禁止向工作容器传递平台配置或挂载宿主机目录。

同一用户的工具会话共用一个容器，各会话使用不同的 Linux UID 和权限为 0700 的工作目录。每人最多同时运行 2 个不同会话，同一会话有任务时拒绝重复运行。全局最多运行 4 个用户容器，空闲 15 分钟回收，用户数据卷保留。容器故障不会回退到 API 本机执行。纯问答与固定的只读检索不分配容器。

使用新版工作镜像时，`runc` 的 root 会话在各自的用户、进程、挂载和 IPC 命名空间内以 UID 0 运行，在外层容器中映射为各自的普通 UID。启动预检通过后才开放该选项。任务完成或取消后按会话清理进程，其他会话可以继续运行。支持用户命名空间 OverlayFS 的内核给每个会话分配独立的软件包层和 APT 锁，已完成任务的安装结果随会话保留。缺少 OverlayFS 支持时，会话可在自己的工作区使用虚拟环境及其他用户目录安装方式。

控制器随包提供 [Moby 24.0.9 的 seccomp 配置](https://github.com/moby/moby/blob/v24.0.9/profiles/seccomp/default.json) 及其 Apache 2.0 许可证。root 会话启动完成后，工作进程叠加过滤器封闭创建命名空间及修改挂载的操作。

管理员在沙箱执行设置中统一分配 CPU、内存和工作区容量。每用户默认 2 核、4096 MiB、10 GiB，上限分别为 4 核、8192 MiB、20 GiB。CPU 与内存按容器限制，新设置在已有任务结束后随下一次调度生效。工作区容量为新卷创建时的软配额，每 2 秒左右检查用量，超限时中止任务，保留文件。软配额不保证磁盘硬上限，生产环境还应监控磁盘余量。已有卷沿用原容量。备份时一并保留控制器状态卷和用户数据卷，旧版容器不自动导入。

用户进程可通过 `TASI_SANDBOX_RESOURCES` 读取本次实际分配的 `vcpus`、`memory_mib` 和 `data_gib`。客户机内核会保留少量内存。由于 [Kata 可能使用 virtio-fs](https://github.com/kata-containers/kata-containers/blob/main/docs/design/architecture/storage.md) 共享文件系统，降权后的会话进程在加载智能体前叠加 seccomp 过滤器，禁止 `statfs` 和 `fstatfs`，所有子进程继承。磁盘容量查询（包括 `df` 和 Python 的 `shutil.disk_usage`）会返回权限错误，依赖此查询的软件可能无法运行。配额数值不能当作剩余空间。

## 上传和切换镜像

管理员在「沙箱 → Docker 镜像管理」上传由 docker save 生成的单镜像 .tar、.tar.gz 或 .tgz 文件。上传完成后点「启用」，或在「执行沙箱」中选择镜像并保存。上传本身不改变当前选择。每种模式首次启用镜像时均在对应运行时下预检，成功后下一次工具任务使用新镜像。同一用户有任务在运行时，等已有任务完成再切换，用户卷和会话工作目录保留。

管理员应只启用来源可信的镜像，普通 Docker 与宿主机共享内核。镜像须与宿主机的 CPU 架构一致，并提供兼容的 Linux 运行库和 /bin/sh。平台只取镜像文件系统，安装受管的 Python 3.12 和 TASI 运行程序，忽略原标签、环境变量、构建触发器、入口命令和卷声明。镜像内的 /usr/local 和 /opt/tasi 同名文件可能被平台覆盖。额外安装在 /opt/venv 的工具可使用其绝对路径。导入需要 Docker 支持本地离线构建，并预留用于解压、重打包和派生镜像的存储空间。

预检失败时保留原配置。正在使用的归档不能删除。需要恢复默认环境时，选择「系统默认」并保存。删除归档不会清理宿主机镜像缓存或用户卷。虚拟机部署仍使用节点管理员配置的运行环境。

## 离线包

在 Linux amd64 或 arm64 上使用 `bash scripts/release/build.sh` 构建。可选用 `--sandbox-image /path/to/image.tar.gz` 指定同架构的沙箱镜像。安装包将包含已校验的 Kata 归档、指定的沙箱镜像、匹配的控制器和工作镜像，首次安装自动创建部署标识并启用 Docker。默认授权所有已登录用户，可用 TASI_DOCKER_USERS 缩小授权范围。跨目录升级时同时保留 .execution-deployment-id、原运行配置、平台工作区和受管卷。需要使用独立虚拟机节点时，可显式传入 `--without-docker-sandbox`。

## 单独构建与启动

需要已在本机安装的 Python 3.12 API 依赖镜像、python:3.12-slim-bookworm 和可在控制器内运行的 /usr/bin/docker。使用干净源码树作为上下文，排除配置、运行数据和缓存。

```bash
# API_IMAGE 指向含完整依赖的本机 API 镜像，TAG 为本次发布版本
docker build --network none --pull=false --build-arg API_IMAGE="$API_IMAGE" -f docker/Dockerfile.execution-deps -t "tasi-agents/execution-deps:$TAG" .
docker build --network none --pull=false --build-arg DEPS_IMAGE="tasi-agents/execution-deps:$TAG" -f docker/Dockerfile.execution-worker -t "tasi-agents/execution-worker:$TAG" .
docker build --network none --pull=false -f docker/Dockerfile.execution-controller -t "tasi-agents/execution-controller:$TAG" .
# DEPLOYMENT_ID 为固定的 16 位小写十六进制部署标识，须在后续升级中沿用
bash scripts/release/start_execution_controller.sh "$TAG" "$DEPLOYMENT_ID"
```

启动 API 前导出以下配置。清空旧节点变量 TASI_VM_HOST、TASI_VM_PORT、TASI_VM_USERS、TASI_VM_CA、TASI_VM_CERT、TASI_VM_KEY。不要启用本地开发或旧版 Docker 沙箱参数。

```bash
export TASI_EXECUTION_BACKEND=docker TASI_REQUIRE_VM=false
export TASI_ALLOW_LOCAL_EXECUTION=false SANDBOX_DOCKER_ENABLED=false
export TASI_DOCKER_USERS='alice,bob'
```

账号名单为空时默认拒绝工具调用。单独设置星号可对所有已登录账号开放。启动脚本使用 CLI 并先检查控制器可用性。控制器随 Docker 自动重启。更新控制器前请先排空任务并停止原控制器，保留状态卷和数据卷。启动脚本会拒绝覆盖版本或部署标识不匹配的控制器。

## 独立验收

使用另外的部署标识，确认测试卷未用于其他环境。仅在独立验收控制器上运行下列脚本。脚本使用两个测试账户、三个会话，验证并发、文件回传、停机持久化与模拟模型调用。测试完停止测试用户容器，数据卷保留。

```bash
bash scripts/release/start_execution_controller.sh "$TAG" "$TEST_DEPLOYMENT_ID" --trial
docker run --rm -i --network none --mount type=volume,src=tasi-execution-link-trial,dst=/run/tasi-execution,readonly python:3.12-slim-bookworm python -I -B - --dedicated-test --models < test/docker_execution_smoke.py
docker stop tasi-execution-trial
```
