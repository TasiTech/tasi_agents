---
name: solution-doc-generator
description: Generate consulting-style solution documents, implementation plans, proposal drafts, and customer-facing scheme materials from project background, pain points, goals, scope, milestones, risks, and visual themes. Use when Codex needs to write a 方案文档、解决方案、实施方案、项目建议书、汇报材料, and optionally search open-license images online and render the result into .docx or .pptx with the bundled Python scripts.
---

# Solution Document Generator

## Overview

Turn scattered business context into a reusable solution-document JSON model first, then render that model into `.docx`, `.pptx`, or both.

Prefer this skill when the user wants a delivery-ready proposal or implementation plan instead of a loose prose answer.

## Working Contract

Normalize the request into a structured brief with these fields:

- project name
- document title
- customer or business unit
- author
- date
- executive summary
- sections
- milestones
- risks
- next actions

If the user provides only raw notes, infer a reasonable structure conservatively and make assumptions explicit in the content.

## Output Strategy

Use this sequence:

1. Extract the project background, current pain points, target goals, scope boundaries, timeline, and constraints.
2. Build a JSON payload that follows [`references/solution_schema.md`](references/solution_schema.md).
3. If the user wants illustrations, add `cover_image`, `summary_image`, or section-level `image` objects with `query` text.
4. Fetch online images before rendering.
5. Render `.docx`, `.pptx`, or both with the bundled scripts.

## Writing Rules

Keep the document practical and decision-oriented.

- Start from business context, not product slogans.
- State the problem diagnosis before the solution design.
- Make every major section end with a conclusion, recommendation, or action.
- Use concise bullets for PPT-oriented content.
- Use fuller explanations for DOCX-oriented content, but keep paragraphs short.
- If important input is missing, write the assumption into the document instead of hiding it.

## JSON Workflow

When generating the intermediate JSON:

1. Read [`references/solution_schema.md`](references/solution_schema.md).
2. Use [`assets/sample_solution.json`](assets/sample_solution.json) as the starting pattern when helpful.
3. Keep section count between 4 and 8 unless the user clearly needs more.
4. Keep each bullet short enough to fit on a slide if the user may later ask for PPT output.
5. When using illustrations, prefer one image for the cover or summary and at most one image per section.

## Image Workflow

### Declare image intent in JSON

Use one of these optional fields:

- top-level `cover_image`
- top-level `summary_image`
- per-section `image`

Each image object can contain:

```json
{
  "query": "smart campus control room",
  "caption": "智慧园区运营示意图"
}
```

The fetch script fills in:

- `path`
- `image_url`
- `source_url`
- `source`
- `provider`
- `creator`
- `license`
- `alt_text`

### Fetch online images

Run:

```bash
python resource/skills/solution-doc-generator/scripts/fetch_openverse_images.py input.json
```

This updates the JSON in place and downloads images to `generated-images/` by default.

### One-step build with image fetching

Run:

```bash
python resource/skills/solution-doc-generator/scripts/build_solution_bundle.py input.json output-prefix --fetch-images
```

Use this when the user wants both Office files and online illustrations in one pass.

### Image selection guidance

- Use descriptive search phrases tied to the section topic.
- Prefer architecture diagrams, dashboards, campuses, factories, offices, or operations scenes over decorative stock photos.
- Avoid crowded images with embedded text unless the image itself is the subject.
- Keep image count low so the document stays readable.
- Preserve image attribution fields in the JSON.

## Rendering Workflow

### Generate DOCX

Run:

```bash
python resource/skills/solution-doc-generator/scripts/build_solution_docx.py input.json output.docx
```

The DOCX renderer produces:

- cover title and metadata
- optional cover and summary illustrations
- section headings with bullets and optional subsections
- optional section illustrations with attribution
- milestone table
- risk table
- next actions

### Generate PPTX

Run:

```bash
python resource/skills/solution-doc-generator/scripts/build_solution_pptx.py input.json output.pptx
```

The PPTX renderer produces:

- cover slide
- summary slide
- one slide per core section
- image-aware two-column layout when a valid image is available
- milestone slide
- risk slide
- closing slide

### Generate Both

Run:

```bash
python resource/skills/solution-doc-generator/scripts/build_solution_bundle.py input.json output-prefix
```

This writes:

- `output-prefix.docx`
- `output-prefix.pptx`

## File-Naming Guidance

Unless the user specifies otherwise, derive names from the project:

- `<project-name>-solution.json`
- `<project-name>-solution.docx`
- `<project-name>-solution.pptx`

Use lowercase ASCII names with hyphens when writing files automatically.

## Validation

Before finishing:

1. Check that all required top-level fields exist in the JSON.
2. Ensure sections, milestones, and risks are not empty placeholders.
3. If image fetching was requested, verify that image `path` fields now exist on disk.
4. If you generated files, confirm the output path exists after the script finishes.
5. If a script fails because a dependency is missing, report the exact package needed:
   - `python-docx`
   - `python-pptx`
   - `requests`

## Notes

- The online image step uses Openverse search and stores attribution metadata returned by the API.
- Prefer open-license images and keep attribution in the generated document whenever possible.
