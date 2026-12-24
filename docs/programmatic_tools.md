# 在沙箱代码中批量调用 MCP

LoopAgent 可使用 `programmatic_mcp`，在一次 Python 执行中循环调用本 Agent 已装备的远程 MCP 工具。程序可先筛选、聚合结果，再打印需要交给模型的摘要，减少中间数据进入模型上下文。调用目前按顺序执行。

## 开启

1. 管理员在「沙箱」页面开启 Docker 或受支持的 Linux/macOS 原生沙箱。
2. 在「后台任务与工具策略」开启「程序化 MCP 调用」，设置单次程序的调用上限。
3. 为 LoopAgent 装备远程 HTTP/SSE MCP 工具，开始新的后台聊天任务。

默认关闭程序化调用。默认每段程序最多调用 64 次，可配置为 1–256 次；每次选择 1–16 个工具。Agent 配置 `programmatic_tools: false` 或 `args.programmatic_tools: false` 可单独关闭，不能绕过管理员的总开关。没有远程 MCP 工具时不添加该工具。`programmatic_mcp` 是保留工具名。

模型调用参数示例（`query` 应替换为已装备工具的真实名称和参数）：

```json
{
  "tools": ["query"],
  "timeout": 120,
  "code": "from tasi_tools import call_tool\nimport json\nrows = [json.loads(call_tool('query', {'value': n})) for n in range(3)]\nprint(sum(row['value'] for row in rows))"
}
```

`from tasi_tools import call_tool, list_tools` 只在这段程序中可用，无需安装 SDK。`list_tools()` 返回本次所选工具的描述和参数定义；`call_tool(name, arguments)` 返回工具的文本结果，失败时抛出异常。同名工具需使用 `mcp:服务名:工具名`。打印内容和生成文件沿用沙箱输出、附件下载机制；当前对话关联的附件和产物会恢复到临时工作区。

## 执行与审批

每段程序分配独立的临时工作区，不与普通 Shell/Python 的用户工作区共用。程序通过隐藏目录中的文件请求调用工具，服务端校验工具选择、参数 Schema、调用次数和审批策略后执行。传输不依赖沙箱联网，MCP 的连接配置和认证凭证留在服务端。外部 JSON Schema 引用不会触发服务端网络或文件读取。本功能不开放本地 stdio MCP 或任意服务端函数。

外层 `programmatic_mcp` 和每个内层 MCP 调用分别应用现有审批策略。给外层授权不代表内层自动获准；可在后台聊天中逐次允许、记住本会话授权或拒绝。调用参数和结果写入当前 Run 的工具事件，但只有程序的输出返回外层模型。日志和事件仍受原有大小限制。

执行超时包含程序运行、MCP 调用和审批等待，排队有独立超时。程序退出、超时或任务取消后，不再派发新的内层调用，待审批项取消，并尝试取消本地正在等待的 MCP 请求。已到达远程服务的操作可能已经生效，取消不能撤销其结果。

代码最多 32 KiB，所选工具定义共最多 32 KiB；单次请求最多 64 KiB，单次工具响应最多 1 MiB。沙箱原有的输出、文件、资源限制继续生效。依赖包由沙箱镜像或原生执行环境提供，`tasi_tools` 本身只使用 Python 标准库。临时工作区按沙箱的空闲清理规则回收，不保留 Python 变量。

验证协议、工具选择、参数与调用数限制、审批和取消：

```bash
python -m pytest test/test_programmatic_tools.py -q
```

该协议测试使用模拟启动器，不代替 Docker、bubblewrap 或 Seatbelt 的实际隔离测试。
