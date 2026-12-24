# 用户虚拟机内的会话服务

[`guest.py`](../src/agent/vm/guest.py) 是独立的标准库脚本，仅安装到受信任的 Linux 虚拟机模板内。虚拟机的创建、回收和数据盘由[执行节点](vm_node.md)管理。不要在 Web 服务器、虚拟化宿主或会话容器内启动此脚本。

## 模板选择

按[离线模板准备说明](../scripts/vm/README.md)选择 Docker、原生或双后端。原生会话在用户 VM 内由 systemd 启动 Linux bubblewrap，使用只读 SquashFS、独立临时目录和当前会话的工作区。纯原生模板不要求安装 Docker。节点与模板的运行方式应保持一致，Web 管理员可在已安装的后端之间切换。以下以默认 Docker 模板为例。

## Docker 模板要求

- Linux 提供 virtio-vsock、cgroup v2、内存和交换空间限制、CPU 配额、PID 限制。系统 Python 支持 `AF_VSOCK`，推荐 Python 3.12。虚拟机不需要网卡。
- 使用虚拟机内独立的 Docker Engine 和 `/usr/bin/docker`。服务只连接虚拟机内的 `/var/run/docker.sock`。会话执行身份使用按会话分配的非 root 数字 UID。当前实现要求 Docker 使用默认 UID 映射，不支持 Rootless 和用户命名空间重映射。
- 节点提供独立的已格式化数据盘。将其挂载至 `/var/lib/tasi-guest`，挂载点归 root 所有，启用 `nodev,nosuid`。启动前检查挂载设备。服务发现数据盘未挂载时拒绝工作，绝不自动格式化。
- 管理员离线预置经审核的运行镜像，模板内保留 Python 与 Agent 运行依赖，应用代码位于 `/opt/tasi`。镜像不得声明 `VOLUME`，也不得嵌入平台密钥。启动时锁定本地镜像 ID，执行时禁止拉取镜像。升级需在节点上发布新版模板，旧任务完成后再切换。

## 启动示例

将脚本安装至模板中的 `/opt/tasi-vm/guest.py`，设置为仅 root 可修改。以下 systemd 单元要求数据盘已通过系统挂载配置注册，模板内已安装并启用 Docker。

```ini
[Unit]
Description=TASI VM session service
Requires=docker.service
After=docker.service
RequiresMountsFor=/var/lib/tasi-guest
ConditionPathIsMountPoint=/var/lib/tasi-guest

[Service]
Type=simple
User=root
UMask=0077
Environment=TASI_VM_GUEST_IMAGE=tasi-agent-runtime:latest
Environment=TASI_VM_GUEST_SESSIONS=2
Environment=TASI_VM_GUEST_TIMEOUT=1800
ExecStart=/usr/bin/python3 -I /opt/tasi-vm/guest.py
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
```

两种后端单个会话均限制为 1 vCPU、1536 MiB 内存、128 个进程及 128 MiB 临时目录。这些限制与[用户虚拟机总资源](vm_node.md#执行方式与每用户资源)同时生效。模板选择的会话数和执行超时应与节点的并发和时间上限匹配。两路并发建议至少分配 2 vCPU 和 4 GiB 内存，预留虚拟机系统资源。

## 执行与回收

1. 服务启动时清理本机标记为 `tasi.vm.guest=1` 的遗留容器，验证本地镜像和资源控制能力。仅接受 host CID 2 主动连接的 vsock 9700 端口。
2. 每连接限定一轮任务。首行 JSON 指定 `user_id`、`session_id`、`run_id`，双向消息按行传输，单行最多 8 MiB。脚本拒绝不同用户复用数据盘或相同会话并发运行。
3. 数据目录为 `/var/lib/tasi-guest/sessions/<用户摘要>/<会话摘要>`，仅这一目录绑定到容器的 `/workspace`。本轮附件单独放在 `/workspace/attachments` 的 40 MiB 内存盘，当前运行结束即清空。临时容器禁用网络、移除 capabilities、禁止提权，根文件系统只读。每次任务通过 `python -P -s -u -m src.agent.vm.worker` 执行。
4. 任务退出、收到 `cancel`、连接断开或超时均单独回收本任务。确认容器已移除后，服务发出 `released`。无法确认回收时不释放本地名额，不发送确认帧，由节点执行隔离处理。

同一用户的会话共享虚拟机内核和数据盘总容量。跨用户保护和总预算仍需由虚拟机外部执行节点和权限网关强制执行。模板投入使用前需在独立的 KVM 测试节点验证启动、资源限制、并发执行、断线回收和重启后文件恢复。
