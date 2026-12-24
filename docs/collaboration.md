# 任务监控、会话分支与团队

管理员在「审计 → 任务监控与审计」查看 Agent 任务及沙箱执行，可按账号、状态和执行节点筛选，查看耗时、失败类别、工具派发和审批审计，也可取消活动任务。普通用户继续从自己的聊天取消任务或作出审批决定。管理员监控接口返回运行元数据，聊天内容、工具参数、结果和文件沿用会话权限。已结束任务的列表记录保留约 24 小时，审计记录保留 30 天，可按任务 ID 查询。清理由创建后台任务触发。

在「历史」对现有会话选择「新建分支」，再选择应保留的最后一条消息。分支拥有独立会话 ID，复制到该时点为止的用户消息、最终回复和关联附件。选中「继承此前生成的沙箱文件」时，分支还记录截止该消息时已存在的产物版本。默认会话范围为分支提供独立沙箱目录。部署若选择了跨会话共用目录，目录仍按该部署策略复用。审批授权、正在执行的任务、工具过程和模型中的临时状态各自留在原会话。

在「团队」填写团队名创建团队。团队所有者可凭账号 ID 或用户名添加成员，也可移除成员。成员可共享自己的 Agent 和知识库。Agent 分享时保存含系统提示词的配置快照。成员复制后可在自己的工作区编辑，副本采用接收者的工具和执行策略。个人知识库引用需要重新选择。分享前请检查正文中的凭证。

共享知识库以检索 ID 显示于 Agent 和工作流的知识库列表。成员可检索文本片段和文档名。原始文件、编辑和删除沿用原知识库权限。撤销共享或移除发布者后会拒绝后续检索。多节点部署中，跨节点检索需要所有节点使用同一个共享知识库后端，本地向量库只能在发布者所在节点检索。

## MCP OAuth

在「数据接入 → MCP OAuth 授权」选择可灵 AI 国内站或国际站，点击「授权」，用自己的可灵账号登录。TASI 会自动注册 OAuth 客户端并发现该账号可用的 MCP 工具。发现失败时可在同一处查看原因并重试。智能体工具列表按站点启用可灵 MCP，工作流工具节点选择具体的生图、生视频或任务查询工具。在智能体技能列表可分别启用 **ImageGen** 和 **VideoGen**，按原任务 ID 取回结果。生成使用可灵账户积分。两站分别管理账号、积分和任务。 [可灵官方 MCP 接入指南](https://klingai-developers.github.io/kling-ai-mcp/)

部署管理员在 API 设置以下参数。回调地址使用用户访问的 TASI HTTPS 入口，保留端口和 `/api/agent/oauth/callback` 路径。Docker 安装包的启动脚本支持从运行环境读取这些参数。使用部署密钥管理系统提供的持久 Fernet 密钥，重启和升级时保留密钥。

```text
TASI_MCP_OAUTH_REDIRECT_URI=https://agents.example.com/api/agent/oauth/callback
TASI_MCP_OAUTH_KEY=<Fernet key from the deployment secret store>
```

单节点部署也可设置 `TASI_MCP_OAUTH_MANAGED_KEY=true`，由 API 在受保护的 `.agent-control` 目录生成并持久化密钥。备份、迁移和升级时保留该目录。部署密钥已配置时优先使用部署密钥。

Docker 沙箱需启用 HTTP/HTTPS 联网，可灵任务才能运行。需要其他 OAuth MCP 服务时，由部署管理员通过 `TASI_MCP_OAUTH_PROFILES` 添加受信服务。预注册公开客户端条目填写 `url`、`issuer`、`client_id` 和可选的 `scope`。机密客户端额外配置 `client_secret`，使用动态注册的公开客户端可设置 `dynamic_registration: true` 并省略 `client_id`。普通 MCP 可继续在数据接入中填写启动命令或连接地址。

TASI 校验 MCP 资源和签发方元数据，使用 PKCE S256，并把一次性 state 绑定到发起时的登录会话。每个 MCP 使用当前账号的授权，凭证加密存放。断开后本地工具绑定立即失效，签发方提供撤销端点时也会尝试撤销服务商授权。API 和内置 WebUI 代理对回调路径隐藏查询参数，外部代理也应限制回调访问日志。 [MCP Authorization](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization)

## 多服务器执行

使用一台 HTTPS 入口网关和一个或多个私网执行节点。各进程运行同一版本并连接同一个 Redis，Redis 保存用户登录、团队关系与账号所在节点。每个节点有独立的本地工作区、SQLite 和 Docker 引擎。网关保留用户登录接口，将聊天、会话、文件、Agent、沙箱等请求转发到登录账号固定的执行节点。节点支持同一账号的 HTTP 流式响应和 WebSocket。配置中的 URL 仅能由部署管理员设置。

网关设置 `TASI_EXECUTION_NODES`，例如 `{"east":"http://10.12.0.11:10706","west":"http://10.12.0.12:10706"}`。每个节点只设置自己的 `TASI_EXECUTION_NODE_ID`。各节点的 `TASI_ALLOWED_ORIGINS` 须包含用户访问的 HTTPS 网关源，内部服务端口仅供网关或受信网络访问。必要时在内网使用 HTTPS。管理员可在任务监控选择节点。

首次路由由账号 ID 分配节点，结果持久化在 Redis。初次接入已有用户前，可用 `TASI_EXECUTION_FIXED_ACCOUNTS` 指定已有数据的账号位置，例如 `{"existing-user-id":"east"}`。此配置仅用于尚未分配的账号。移走已有节点前，应先停止相关任务、迁移账号数据并修改持久化分配。节点离线时，已分配账号收到 503，恢复后回到原节点。这个版本按用户分配工作量，各节点分别维护自己的执行队列和并发限制。节点故障不会重放在途任务。

本地回归可运行 `python -m pytest test/test_collaboration.py -q`。OAuth 用例使用模拟授权服务和实际 MCP SDK。设置 `TASI_TEST_NODE_TRANSPORT=1` 后运行 `python -m pytest test/test_execution_node_transport.py -q`，可用两个本地 TCP 节点验证 HTTP 流和 WebSocket 转发。正式部署还需要目标签发方、共享 Redis 和配置好的执行节点。
