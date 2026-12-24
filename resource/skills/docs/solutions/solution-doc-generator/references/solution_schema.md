# Solution Schema

Use this schema for the intermediate proposal model before generating `.docx` or `.pptx`.

## Required Top-Level Fields

```json
{
  "project_name": "smart-campus-upgrade",
  "document_title": "智慧园区升级解决方案",
  "customer": "某集团信息化部",
  "author": "方案团队",
  "date": "2026-03-24",
  "summary": [
    "一句话概括项目背景",
    "一句话概括核心判断",
    "一句话概括实施路径"
  ],
  "sections": [],
  "milestones": [],
  "risks": [],
  "next_actions": []
}
```

## Optional Illustration Fields

You can add images at three levels:

```json
{
  "cover_image": {
    "query": "smart campus skyline",
    "caption": "智慧园区整体形象示意"
  },
  "summary_image": {
    "query": "control room dashboard",
    "caption": "运营总览大屏示意"
  }
}
```

For each section:

```json
{
  "title": "3. 总体解决方案",
  "goal": "通过统一架构和分阶段建设实现业务与技术双向收敛",
  "bullets": [
    "建设统一门户、统一流程、统一数据底座",
    "形成标准接口规范和主数据管理机制"
  ],
  "image": {
    "query": "smart campus platform dashboard",
    "caption": "平台能力与运营视图示意"
  }
}
```

After running the fetch script, each image object may also contain:

```json
{
  "path": "generated-images/section-3-platform.jpg",
  "image_url": "https://...",
  "source_url": "https://...",
  "source": "Openverse",
  "provider": "flickr",
  "creator": "example creator",
  "license": "cc0 1.0",
  "alt_text": "平台能力与运营视图示意"
}
```

## Sections

Each section must contain:

```json
{
  "title": "1. 项目背景与目标",
  "goal": "用一句话说明本节结论",
  "bullets": [
    "要点 1",
    "要点 2"
  ]
}
```

Optional nested subsections:

```json
{
  "title": "2. 建设方案设计",
  "goal": "方案需要兼顾标准化与分阶段落地",
  "bullets": [
    "统一技术底座",
    "统一数据治理"
  ],
  "subsections": [
    {
      "title": "2.1 应用架构",
      "bullets": [
        "前台业务应用层",
        "中台能力层",
        "数据底座层"
      ]
    }
  ]
}
```

## Milestones

```json
{
  "name": "现状调研与蓝图设计",
  "timeline": "第 1-2 周",
  "deliverables": [
    "调研报告",
    "总体蓝图",
    "建设范围确认"
  ]
}
```

## Risks

```json
{
  "name": "多系统接口口径不一致",
  "impact": "影响数据汇聚与指标准确性",
  "mitigation": "先统一主数据与接口规范，再推进集成开发"
}
```

## Next Actions

Use a short list of execution-oriented actions, for example:

```json
[
  "确认一期范围与试点单位",
  "组织业务调研访谈",
  "输出详细实施计划"
]
```

## Authoring Guidance

- Keep `summary` to 3-5 bullets.
- Keep `sections` to 4-8 items.
- Keep each section's `bullets` to 3-6 items.
- Keep `milestones` to 3-6 items.
- Keep `risks` to 3-5 items.
- Prefer short declarative sentences that work in both Word and PowerPoint outputs.
- For images, prefer 1-3 high-signal illustrations for the whole deck.
- Keep `query` concrete enough to avoid generic stock-photo results.
