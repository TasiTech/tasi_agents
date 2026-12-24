---
name: imagegen
description: Generate or transform still images through Kling AI MCP, including text-to-image, image-to-image and retrieval of existing image tasks.
metadata:
  display_name: ImageGen
---

# ImageGen

1. 通过 `tool_search` 查找用户已启用站点的可灵文生图、图生图和任务查询工具。用工具实际返回的参数结构和当前账号可用的模型。用户提供参考图时，确认可分享给可灵并使用工具接受的素材格式。
2. 根据需求组织主体、构图、风格、宽高比和需要保留的细节。仅咨询方案或提示词时只给方案。用户要求生成时，按请求的数量提交，沿用工具审批。两站都已启用且无法判断应使用哪个积分账号时，先确认站点。
3. 记录返回的任务 ID，用同一站点查询原任务。等待超时、任务仍在运行或提交结果不明时，返回已知状态和任务 ID，继续核对原任务。
4. 任务成功后，若沙箱可联网且文件符合交付限制，从结果响应下载图片到本次会话的 `outputs/`，用 `present_files` 交付。下载不携带 OAuth 请求头。无法保存时交付可灵结果链接。

发现不到工具时，提示在「数据接入 → MCP OAuth 授权」绑定可灵账号，再给智能体启用该站点的 MCP 服务。
