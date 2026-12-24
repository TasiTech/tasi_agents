---
name: videogen
description: Generate videos through Kling AI MCP from text or a starting image, follow the original asynchronous video task and deliver the finished clip.
metadata:
  display_name: VideoGen
---

# VideoGen

1. 通过 `tool_search` 查找用户已启用站点的可灵文生视频、图生视频和任务查询工具。根据当前账号可用模型和实际工具定义确定分辨率、时长、宽高比及首帧等参数。用户提供首帧时，确认可分享给可灵并使用工具接受的素材格式。
2. 在提示词中写清主体运动、镜头运动和应保持一致的元素。用户只要分镜或方案时只给方案。用户要求生成时，按明确授权的次数提交并沿用工具审批。两站都已启用且无法判断应使用哪个积分账号时，先确认站点。
3. 记录返回的任务 ID，用同一站点的查询工具检查原任务。仍在生成时返回状态和任务 ID。遇到等待超时或提交状态不明，优先核对原任务和最近任务，避免重复提交。
4. 视频完成后，若沙箱可联网且文件符合交付限制，从结果响应下载 MP4 到本次会话的 `outputs/`，用 `present_files` 提供预览和下载。下载不携带 OAuth 请求头。文件超出限制或无法保存时，交付可灵结果链接。

发现不到工具时，提示在「数据接入 → MCP OAuth 授权」绑定可灵账号，再给智能体启用该站点的 MCP 服务。
