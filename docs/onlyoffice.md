# ONLYOFFICE 只读预览

会话产物、文档页和知识库附件共用 Office 查看器。支持 `.docx`、`.pptx` 和 `.xlsx`。启用自托管 ONLYOFFICE Docs 后，查看器直接打开原文件。PPT 按整页适配窗口，Word 按页宽适配，Excel 保留工作表和单元格布局。下载入口提供原文件。

未启用 ONLYOFFICE 时，TASI 使用内置隔离渲染环境提供 PDF 版式快照。快照用内置渲染镜像、普通用户和断网配置生成。只有版式快照也失败时，用户才可以主动打开简易预览。

## 启用

在 TASI 部署的 `.env` 填写以下三项，然后用原启动脚本重新启动 API。

| 配置 | 用途 |
| --- | --- |
| `TASI_ONLYOFFICE_URL` | 用户浏览器访问文档服务的地址。本机 HTTP 调试可用 `http://127.0.0.1:8082`。HTTPS WebUI 应使用用户浏览器信任的 HTTPS 地址。 |
| `TASI_ONLYOFFICE_SOURCE_URL` | 文档服务访问 TASI 的地址。同一 Docker 网络可用 `http://api:10706`。经 WebUI 代理取文件时填写 `https://tasi.example.com/api` 这种包含 `/api` 的地址。多执行节点部署时，每个节点应填写当前节点可达的地址。 |
| `TASI_ONLYOFFICE_JWT_SECRET` | 与文档服务的 `JWT_SECRET` 一致。用 `openssl rand -hex 32` 生成并保存在服务端。 |

### 在 TASI Docker 网络中启动文档服务

先启动 TASI。在源代码根目录执行以下命令，离线安装包使用包内的 `docker-compose.onlyoffice.yml`。

```bash
docker compose -p tasi-onlyoffice --env-file .env -f docker/docker-compose.onlyoffice.yml up -d
```

Compose 默认加入 `tasi-agents_default`。如果 TASI 使用了带部署标识或自定义项目名的网络，用 `docker network ls` 找到 API 容器所在网络，并在 `.env` 设置 `TASI_ONLYOFFICE_NETWORK`。文档服务默认发布在宿主机的 `127.0.0.1:8082`。生产环境可通过使用独立主机名的 HTTPS 反向代理访问该端口，并把 `TASI_ONLYOFFICE_URL` 设为代理入口。若与 WebUI 共用主机名，代理应在转发文档服务请求时移除 TASI 的会话 Cookie。离线环境需提前导入同架构的 `onlyoffice/documentserver` 镜像，可用 `TASI_ONLYOFFICE_IMAGE` 指定已导入的版本。

WSL 源码开发时可新建专用 Docker 网络，并将 `TASI_ONLYOFFICE_NETWORK` 设为该网络名。用 `docker network inspect` 查出它的网关地址，让 `run_server.sh --host <网关地址>` 在该地址启动 API。将 `TASI_ONLYOFFICE_SOURCE_URL` 和 `TASI_DEV_API_URL` 都指向这个 API 地址，前者供文档服务回源，后者供 Vite 代理使用。浏览器仍可用 `http://127.0.0.1:8082` 访问文档服务。

### 接入已部署的 ONLYOFFICE Docs

启用浏览器与出站请求的 JWT 签名，出站签名使用 `Authorization: Bearer` 请求头，并使用相同的共享密钥。如果文档服务启用了单独的出站密钥，将其与上述配置统一。若部署需要兼容对私网源地址的访问，在隔离的文档服务网络中按官方说明配置请求过滤。确认浏览器能加载 `/web-apps/apps/api/documents/api.js`，且文档服务能访问 `TASI_ONLYOFFICE_SOURCE_URL`。

## 文件权限和版式

TASI 在签发查看器配置前检查登录身份和文件归属。文档服务下载时需同时提交自身签名及短期文件授权，授权只对应一个用户和一个文件版本。ONLYOFFICE 以只读模式打开，文件更新后重新打开即可加载新版。

使用与源文件一致的字体可减少换行、分页和表格尺寸的变化。把已获授权的字体安装到文档服务后，按官方说明重新生成字体列表，再用实际模板核对 PPT 母版、Excel 图表和 Word 分页。不同 Office 引擎对部分效果的绘制可能有差异。 [ONLYOFFICE 添加字体](https://helpcenter.onlyoffice.com/zh/docs/configuration/community/docker/install-fonts)

[ONLYOFFICE 只读配置](https://api.onlyoffice.com/docs/docs-api/get-started/how-it-works/viewing) · [Docker 安装说明](https://helpcenter.onlyoffice.com/docs/installation/community/docker/installing/install) · [JWT 配置](https://helpcenter.onlyoffice.com/docs/configuration/enterprise/docker/configure-jwt)
