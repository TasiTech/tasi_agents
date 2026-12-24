# 智能体版本

在「智能体」编辑系统提示词和工具，点击「保存草稿」记录配置。版本面板可以选择一版并展开对比。选择较新的草稿后点击「发布」，选择比当前生产版更早的版本后点击「回滚」。两项操作分别确认，新启动的任务读取生效后的配置。

原有创建和保存操作也会记录版本。版本按用户隔离，发布和回滚时校验当前生产版本号。若有其他操作先修改了生产版，刷新版本列表后再试。

## 系统提示词

提示词随智能体配置一起保存、发布和回滚。编辑使用过旧 Prompt 引用的智能体时，编辑器显示原模板文本。保存或发布时系统会把模板写入智能体版本，保留 `{{current_date}}`、`{{current_datetime}}`、`{{user_id}}` 和已有自定义变量的运行时替换。旧 Prompt 数据可供历史版本和已有引用继续读取。

## 沙箱模式

管理员在「沙箱 → 执行沙箱」统一设置所有智能体的运行环境。发布和回滚只变更智能体配置，历史版本中的沙箱设置不再生效。

版本快照保存提示词和工具等智能体配置。敏感凭证在使用历史版本时从当前配置保留。实时配置位于用户 `agents/*.yaml`，版本历史存放于 workspace 根目录的 `.agent-control/catalog.sqlite3`。

## 接口

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| GET | `/agent/revisions/agent/{name}` | 版本列表及当前生产版 |
| GET | `/agent/revisions/agent/{name}/{version}` | 指定版本内容 |
| POST | `/agent/revisions/agent/{name}` | 保存草稿，正文 `{ "payload": { ... } }` |
| POST | `/agent/revisions/agent/{name}/publish` | 发布，正文 `{ "version": 2, "expected_production": 1 }` |
| POST | `/agent/revisions/agent/{name}/rollback` | 回滚，正文 `{ "version": 1, "expected_production": 2 }` |

首次发布传 `expected_production: 0`。生产版发生变化时返回 409。针对更早版本的回滚同样需要提供预期的生产版本号。
