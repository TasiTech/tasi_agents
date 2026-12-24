# 离线发布包启用用户虚拟机

新版离线 Docker 发布包**默认要求工具型智能体在用户虚拟机中运行**。不配置执行节点时，直接运行 `./install.sh webui` 即可使用纯 `LLMAgent` 和无工具的只读 `RAGAgent` 问答。工具型任务会被拒绝，Web API 不挂载 Docker 套接字，也不连接 libvirt。

需要工具时，Web API 使用独立客户端证书连接专用执行节点。该节点为每个用户启动一台虚拟机，同一用户的多个会话在其中并行执行。以下两节说明如何安装执行节点和模板、授权工具用户。只使用问答时可跳过这两节，保留默认配置。

升级旧部署请删除单独设置的 `TASI_REQUIRE_VM=false`，将 `SANDBOX_DOCKER_ENABLED` 改为 `false`，并停用旧的 Docker 套接字挂载。暂时只需要问答时可将所有 `TASI_VM_*` 连接和用户配置留空。

## 1. 分开准备三类部署资源

| 位置 | 使用的资源 | 操作 |
| --- | --- | --- |
| Web 主机 | 离线包中的安装脚本、配置及 `images/tasi-agents-images.tar` | 按下文启动 WebUI 和 API |
| 执行节点 | `vm-node/`、系统 libvirt 绑定与审核后的系统模板 | 按[执行节点说明](vm_node.md)配置专用内网地址和证书 |
| 用户 VM 模板 | `guest-media/` | 在一次性构建虚拟机内安装[会话服务](vm_guest.md)与执行镜像 |

在已安装 Python 3.12、Docker 和 `sha256sum` 的受信任构建机上运行以下命令。构建参数 `--include-vm-worker` 额外生成客户机和节点两套资源。省略该参数时仅包含 Web 发布资源和文档。Web 主机安装脚本不会加载客户机镜像或安装节点服务。若需支持会话内安装 Python 包，构建前先按[离线依赖说明](vm_packages.md)审核并预置 wheel。

```bash
./scripts/release/build.sh --version 1.0.0 --variant api-webui-external --include-vm-worker
```

发布脚本已调用 `prepare_guest.py bundle`，并将 `linux/amd64` 的 `tasi-agent-runtime:1.0.0` 另存为 `guest-media/runtime.tar`，即使 Web 端目标架构是 ARM 也保持客户机架构不变。在发布包根目录校验传输完整性。

```bash
(cd guest-media && sha256sum -c SHA256SUMS)
(cd vm-node && sha256sum -c SHA256SUMS)
sha256sum guest-media/runtime.tar
```

1. 审核资源后，通过独立可信渠道登记 `runtime.tar` 的 SHA-256。将 `guest-media/` 中的 `guest.py`、`prepare_guest.py`、`tasi-vm-guest.service` 和 `runtime.tar` 制作为只读介质。按[离线准备指南](../scripts/vm/README.md)第 2 节在空白构建虚拟机执行校验和安装。不要提前导入镜像，安装工具会锁定实际镜像 ID。封装后单独核对 raw 系统盘摘要。
2. 节点管理员按指南第 3 节将 `vm-node/src/agent/vm/` 安装到 `/opt/tasi-node/src/agent/vm/`，使用 `vm-node/scripts/vm/` 中的 `tasi-vm-node.service` 和 `node.example.json`，根据实际地址和 raw 系统盘摘要创建 `/etc/tasi-node/node.json`。证书和私钥在各自的主机上单独配置。模板中不包含平台配置、证书或用户数据。

如需原生执行，按[原生会话构建步骤](../scripts/vm/README.md#可选的-linux-原生会话)另行生成并核验 `native.squashfs`。在模板中安装原生或双后端，再按[节点说明](vm_node.md#执行方式与每用户资源)设置支持的执行方式及资源上限。只给 Web 服务升级无法改变已有模板的运行能力。

## 2. 配置 Web 主机

执行节点的任务端口默认使用 TCP 9743。仅允许受信任的 Web API 通过内网访问。WebUI 的 HTTPS 证书与内部双向 TLS 证书分开管理。以下示例只包含路径，实际 PEM 文件应单独安装在 Web 主机受保护目录中，避免放进发布包、工作区或共享目录。

### 部署执行节点

在解压后的 Web 安装目录中配置 `.env`。每个变量只保留一个定义。执行节点、授权用户和双向 TLS 文件由服务部署统一管理，网页无需填写。

```dotenv
TASI_REQUIRE_VM=true
TASI_ALLOW_LOCAL_EXECUTION=false
SANDBOX_DOCKER_ENABLED=false
TASI_VM_HOST=vm-node.example.internal
TASI_VM_PORT=9743
TASI_VM_USERS=alice,bob
TASI_VM_CA=/etc/tasi-vm/node-ca.pem
TASI_VM_CERT=/etc/tasi-vm/client.pem
TASI_VM_KEY=/etc/tasi-vm/client-key.pem
```

- `TASI_VM_HOST` 填写 API 容器可达且与证书匹配的主机名或 IP。端口单独设置。可以先挂载完整的三份证书文件，后续再补充地址和授权名单并重启服务。
- `TASI_VM_USERS` 填写逗号分隔的用户 ID。默认空名单，单独填 `*` 表示授权所有用户。管理员也需要执行权限。若已在旧版本保存管理员配置，其节点和授权名单仍优先于部署默认值。
- Compose 和 Docker CLI 把三个 TLS 文件单独只读挂载到 API 容器的 `/run/tasi-vm/`。启动前在禁用网络的临时容器中检查 CA、客户端证书链和私钥。缺少任一文件或密钥不匹配时拒绝启动。首次安装执行 `./install.sh webui`，重启或轮换证书后执行 `./startup.sh webui`。
- 安装和启动脚本也可通过以下一次性参数指定部署值。命令行值优先于 `.env`，不会写回文件。

```bash
./startup.sh --vm-sandbox --vm-users alice,bob \
  --vm-host vm-node.example.internal --vm-port 9743 \
  --vm-ca /etc/tasi-vm/node-ca.pem \
  --vm-cert /etc/tasi-vm/client.pem \
  --vm-key /etc/tasi-vm/client-key.pem webui
```

### 仅限本机开发的管理员例外

在独立开发环境中使用 `./startup.sh --local-dev webui` 可为管理员临时启用本机执行，普通账号仍须使用 VM。开发环境应与线上数据、证书、外部代理和公开的 WebUI 完全分开。安装脚本也接受 `--local-dev`。开发模式下，API、WebUI 和选装的 MinerU、vLLM 服务在宿主机仅绑定 `127.0.0.1`，各端口变量只接受纯数字。脚本拒绝对外监听地址、`--vm-*` 参数和节点配置。

使用环境变量时，部署管理员必须同时设置 `TASI_REQUIRE_VM=false` 和 `TASI_ALLOW_LOCAL_EXECUTION=true`，单独设置任一项会被发布脚本拒绝。开启开发例外后仍默认不挂载 Docker 套接字。确需使用本机 Docker 的受信任开发人员可额外传入 `--docker-sandbox`，此操作将向 API 授予主机 Docker 管理权限。切勿在面向用户的部署中启用开发例外。

## 3. 验收与维护

1. 确认 Web API 容器的挂载列表中没有 Docker 套接字，且三个 TLS 文件的写入权限均为关闭。管理员在「沙箱 → 执行沙箱」选择模板支持的执行方式，保存自定义规格。首次使用工具后，在「用户虚拟机」核对实际分配。运行任务时修改规格，确认当前任务完成后下次分配的 CPU 和内存更新，原有数据卷容量和会话文件保持不变。
2. 用未授权测试账号验证纯问答正常、调用工具被拒绝。用已授权账号在两个会话同时执行任务，检查同一台虚拟机内有两个独立会话。验证取消其中一个不会取消另一个。
3. 在测试环境模拟节点不可用，确认工具型任务明确失败，平台不回退到本地执行。若连接失败，核对节点监听地址、防火墙、证书主机名、证书用途、信任链和有效期。
4. 升级前排空执行中的任务，保存控制状态和对应的数据盘。按相同版本升级节点、模板和 Web 端。回滚时使用兼容 VM 策略的上一版本，保留 `TASI_REQUIRE_VM=true`。

### 双用户并发和冷启动验收

在与发布包同版本的源码目录运行下列测试。默认本地用例使用独立工作进程、临时文件和模拟虚拟化后端，不连接执行节点。

```sh
python -m pytest -q 'test/test_vm_channel.py::test_vm_session_acceptance[local]'
```

真实测试仅用于独立的验收节点。配置至少两台 VM 的容量，每台两个并行会话，预装模板，并在验收机配置上文的 `TASI_VM_HOST`、`TASI_VM_PORT`、`TASI_VM_CA`、`TASI_VM_CERT`、`TASI_VM_KEY`。测试进程读取本机可用的 PEM 文件路径。默认测试 Docker。验证已启用的原生模板时，额外设置 `TASI_VM_ACCEPTANCE_RUNTIME=native`。不要对生产节点执行。

```sh
TASI_REQUIRE_VM=true TASI_VM_USERS=vm-check-a,vm-check-b \
TASI_VM_ACCEPTANCE=dedicated-test-node \
python -m pytest -q -rs 'test/test_vm_channel.py::test_vm_session_acceptance[kvm]'
```

用例要求初始清单为空或只包含上述两个已关机的测试账号。它使用固定工作流，无需模型 API，实测两台 VM 内三个会话同时等待审批、同名文件内容隔离、下载成果摘要以及第一位用户关机后的数据盘读取。最后尝试关闭空闲测试 VM，保留测试账号及数据盘供复查。输出为 `skipped` 表示没有进行真实验收。还需完成前述 Web 登录、取消、不可用状态和容量检查。
