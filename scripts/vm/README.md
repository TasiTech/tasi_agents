# 离线准备 TASI 用户虚拟机

本目录提供模板构建工具和两个不同角色的 systemd 单元。请先阅读[节点部署前提](../../docs/vm_node.md)与[会话服务要求](../../docs/vm_guest.md)。工具不会创建虚拟机、格式化磁盘、自动发布模板或修改线上节点。

| 文件 | 使用位置 | 用途 |
| --- | --- | --- |
| `prepare_guest.py` | 管理员工作站及空白构建机 | 生成最小化离线目录、校验归档、安装会话服务 |
| `tasi-vm-guest.service` | 用户虚拟机模板 | 开机核对数据盘，启动会话服务 |
| `tasi-vm-node.service` | 专用 KVM 执行节点 | 以专用账号运行虚拟机管理服务 |
| `node.example.json` | 专用 KVM 执行节点 | 示例私网地址、模板摘要占位值及初始调度配额 |

## 1. 管理员工作站

在受信任的构建环境中使用 Python 3.12，从仓库根目录生成离线文件。构建机需要 Docker 构建工具。Linux 示例使用 `sha256sum`。默认使用 Docker 会话，纯原生模板只需执行第一行生成离线脚本，然后按本节下方的原生步骤制作根文件系统。

```sh
python3 scripts/vm/prepare_guest.py bundle --output guest-media
docker build --platform linux/amd64 -f docker/Dockerfile.vm-worker -t tasi-agent-runtime:v1 .
docker image save --output guest-media/runtime.tar tasi-agent-runtime:v1
sha256sum guest-media/runtime.tar
```

在管理员审核镜像、脚本及依赖后，通过独立可信渠道登记归档的 SHA-256。将 `guest-media` 内的三个文件和 `runtime.tar` 一同制作成只读光盘介质。无需复制项目目录、平台配置、证书、用户文件或任何密码。摘要校验用于确认与已审核的归档一致。

### 可选的 Linux 原生会话

原生会话仍运行在用户的 KVM 虚拟机内。若选用原生或双后端模板，在支持 Linux 权限和符号链接的构建机上使用 Buildx、`squashfs-tools` 和一个全新的空目录导出 worker。以下命令从同一个 Dockerfile 生成独立根文件系统。将 `native.squashfs` 的摘要单独登记，再将该文件加入上述只读介质。纯原生模板无需 `runtime.tar`。

```sh
mkdir native-root
docker buildx build --platform linux/amd64 -f docker/Dockerfile.vm-worker \
  --output type=local,dest=native-root .
mkdir -p native-root/dev native-root/proc native-root/tmp native-root/workspace
chmod 0755 native-root native-root/dev native-root/proc native-root/workspace
chmod 1777 native-root/tmp
mksquashfs native-root guest-media/native.squashfs -noappend -all-root -no-xattrs
sha256sum guest-media/native.squashfs
```

## 2. 一次性 KVM 构建虚拟机

仅使用新创建的离线 x86_64 KVM 构建虚拟机。配置 Q35、BIOS、virtio 系统盘 `/dev/vda`、virtio-vsock 和 ACPI。预装 Python 3.12、systemd、util-linux，启用 cgroup v2。使用独立光驱加载只读构建介质。不要接入 `/dev/vdb` 或任何用户盘。

| 安装参数 | 构建虚拟机预装条件 | 只读介质中的运行归档 |
| --- | --- | --- |
| `--backend docker`（默认） | 启用本地 Docker Engine，镜像库、卷和容器为空 | `runtime.tar` |
| `--backend native` | 非 setuid 的 `/usr/bin/bwrap`、`systemd-run`、用户命名空间、SquashFS 和 loop 挂载支持，允许专用会话服务使用这些能力。无需安装 Docker | `native.squashfs` |
| `--backend both` | 满足上述两行条件 | 两份归档 |

**禁止使用生产主机、用户虚拟机或运行用户任务后的磁盘制作模板。** 安装命令要求管理员确认构建机来源，并检查虚拟化类型、磁盘、挂载配置、既有服务及 Docker 资源。检查无法替代对原始系统镜像来源的审核。

在构建机本地控制台以 root 执行。以下按只读介质已挂载在 `/media/tasi` 编写，`RUNTIME_SHA256` 需由管理员设置为前一步独立保存的 64 位摘要。

```sh
cd /media/tasi
python3 -I prepare_guest.py verify --archive runtime.tar --sha256 "$RUNTIME_SHA256"
python3 -I prepare_guest.py install --archive runtime.tar --sha256 "$RUNTIME_SHA256" --confirm-clean-build-vm
```

`verify` 仅读取归档。`install` 再次核对摘要，从同一文件描述符导入唯一的 linux/amd64 镜像，拒绝隐式挂载卷。安装后镜像完整 ID 固定在 `/etc/tasi-vm-guest.conf`。会话数和执行时限默认是 2 与 1800 秒，可通过 `--sessions`、`--timeout` 调整，并同步更新节点配置。运行时的镜像身份不依赖可变标签。

### 原生或双后端安装

在全新的构建虚拟机上选择下列安装方式之一，跳过上方的 Docker 安装命令。`NATIVE_SHA256` 取自独立保存的原生归档摘要。纯原生示例为

```sh
cd /media/tasi
python3 -I prepare_guest.py install --backend native --archive native.squashfs \
  --sha256 "$NATIVE_SHA256" --confirm-clean-build-vm
```

双后端示例为

```sh
cd /media/tasi
python3 -I prepare_guest.py install --backend both --archive runtime.tar \
  --sha256 "$RUNTIME_SHA256" --native-archive native.squashfs \
  --native-sha256 "$NATIVE_SHA256" --confirm-clean-build-vm
```

安装工具复核原生归档副本的摘要，写入 `/etc/fstab`，由系统开机将根文件系统只读挂载到 `/opt/tasi-vm/rootfs`。启用原生时，确保节点的 `runtimes` 与模板一致。仅原生时填 `["native"]`，双后端时填 `["docker", "native"]`。服务收到 `run_native` 才启动原生会话，缺少运行条件时拒绝任务。旧版模板只支持 `run`，需要更新模板后才能接收原生任务。

原生会话由虚拟机内的 [systemd-run](https://man7.org/linux/man-pages/man1/systemd-run.1.html) 以非特权 UID 启动 [bubblewrap](https://manpages.debian.org/trixie/bubblewrap/bwrap.1.en.html)。worker 使用独立的 PID、网络和文件系统命名空间，持久化写入限于当前会话的 `/workspace`。附件与临时目录使用独立 tmpfs。发送任务前核对 [cgroup v2](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html) 中的 1 核 CPU、1536 MiB 内存、禁用交换和 128 个任务限额。取消后必须确认临时服务退出且 cgroup 清空，才会释放会话。模板验收时还需实测两个并发会话、取消和重试、节点重启、受限网络及隔离文件持久化。

工具在构建虚拟机中复制 `guest.py` 和 `skill_mount.py`、安装服务单元、配置数据盘挂载点及 `/etc/fstab`，设置服务开机启动。Docker 与原生会话共用[会话工作区目录结构](../../docs/docker_online_sessions.md#个人技能和会话工作区)。更新模板时需要同时更新会话服务和 worker 镜像。构建阶段没有数据盘，不会立即启动会话服务。若安装中途失败，请检查原因并从新的空白构建机重试。不要为同一模板重复导入镜像。

完成后按组织的镜像规范封装系统，确认没有管理员凭据和个性化数据。关机，卸载构建介质，导出独立的 raw 系统盘。单独计算并审核最终 **raw 系统盘** 的 SHA-256，填入节点的 `template_sha256`。该摘要与 Docker 归档摘要及镜像 ID 各不相同。

## 3. 专用执行节点

由节点管理员按现有变更流程安装。这里不提供生产节点自动安装命令。

1. 使用受限的 `tasi-node` 用户和同名组，允许其通过本机 libvirt 管理专用 KVM 实例。系统解释器 `/usr/bin/python3` 需带有 libvirt 绑定。单元采用 `PYTHONPATH=/opt/tasi-node/src/agent`，仅将仓库的 `src/agent/vm/` 以只读代码目录安装到 `/opt/tasi-node/src/agent/vm/`。无需安装 Web 服务。
2. 将 `node.example.json` 复制为 `/etc/tasi-node/node.json`，更换私网地址和模板摘要。仅授权平台访问此端口。预先创建受保护的模板和虚拟机磁盘目录。若改用其他磁盘目录，请同步调整服务单元的 `ReadWritePaths` 与 `RequiresMountsFor`。
3. 由节点管理员在 `/etc/tasi-node/` 配置部署专属的 `client-ca.pem`、`node.pem`、`node.key`。私钥仅允许必要的服务账号读取，绝不能进入会话模板。平台使用独立的客户端身份。
4. 安装 `tasi-vm-node.service`，先在专用验收环境核对服务配置、双向 TLS、真实虚拟机启动、模板摘要、多个会话同时执行、取消任务与故障恢复。核对通过后再分批启用工具型 Agent。

节点负责为每位用户分配独立数据盘。客户机只挂载既有的 ext4 数据卷，不格式化或修复磁盘。启动前发现数据卷缺失、设备或挂载策略不符时，会话服务不接单。

### 资源分配

按[节点配置说明](../../docs/vm_node.md#执行方式与每用户资源)设置 `hypervisor` 默认规格、`resource_caps` 上限和模板实际支持的 `runtimes`。示例配置的默认值和上限均为 2 vCPU、4096 MiB 内存和 10 GiB 数据盘。提高 Web 端可选上限前，请核对节点总容量。

Web 管理员在「沙箱 → 执行沙箱」选择跟随节点或自定义每位用户的 VM 资源。CPU 和内存变更会在下次请求时等待原任务完成，数据盘容量只用于新建卷。单个会话仍受模板中的进程、CPU 和内存限制。

## 4. 本地校验

在仓库根目录运行 `python -m pytest -q test/test_vm_provision.py test/test_vm_guest.py`。这些测试使用临时目录、模拟的 Docker 响应和本机套接字，不会安装服务或操作真实虚拟机。

参考 [Docker 离线导入](https://docs.docker.com/reference/cli/docker/image/load/)、[systemd 单元启动条件](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)和 [findmnt 挂载检查](https://man7.org/linux/man-pages/man8/findmnt.8.html)。
