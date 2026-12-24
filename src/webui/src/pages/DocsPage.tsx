import { useEffect, useMemo, useState } from "react";
import type { UiLanguage, TranslateFn } from "../types";
import { normalizeMarkdownForRender, renderMarkdownToHtml } from "../utils/markdown";
import apiZh from "../../../../docs/api.md?raw";
import apiEn from "../../../../docs/api_en.md?raw";

interface DocsPageProps {
  language: UiLanguage;
  tr: TranslateFn;
}

type DocLanguage = "zh" | "en";

interface DocSection {
  title: string;
  content: string;
}

function cleanApiMarkdown(source: string): string {
  return source
    .replace(/\r\n/g, "\n")
    .split("\n")
    .filter((line, index) => index !== 2 || !line.includes("api_en.md"))
    .join("\n")
    .trim();
}

function splitApiSections(source: string): DocSection[] {
  const lines = cleanApiMarkdown(source).split("\n");
  const sections: DocSection[] = [];
  let current: DocSection | null = null;

  for (const line of lines) {
    const heading = line.match(/^##\s+(.+)$/);
    if (heading) {
      if (current) {
        sections.push({ ...current, content: current.content.trim() });
      }
      current = {
        title: heading[1].replace(/`/g, ""),
        content: line,
      };
      continue;
    }

    if (current) {
      current.content += `\n${line}`;
    }
  }

  if (current) {
    sections.push({ ...current, content: current.content.trim() });
  }

  return sections.filter((section) => !["通用约定", "根接口", "Conventions", "Root"].includes(section.title));
}

export default function DocsPage({ language, tr }: DocsPageProps): JSX.Element {
  const [docLanguage, setDocLanguage] = useState<DocLanguage>(language);
  const [activeSectionIndex, setActiveSectionIndex] = useState(0);

  useEffect(() => {
    setDocLanguage(language);
  }, [language]);

  const markdown = docLanguage === "zh" ? apiZh : apiEn;
  const sections = useMemo(() => splitApiSections(markdown), [markdown]);
  const activeSection = sections[Math.min(activeSectionIndex, Math.max(sections.length - 1, 0))];
  const html = useMemo(() => renderMarkdownToHtml(normalizeMarkdownForRender(activeSection?.content || "")), [activeSection]);

  useEffect(() => {
    setActiveSectionIndex((index) => Math.min(index, Math.max(sections.length - 1, 0)));
  }, [sections.length]);

  const goToSection = (index: number): void => {
    setActiveSectionIndex(index);
  };

  return (
    <section className="docs-page">
      <div className="docs-toolbar">
        <div className="docs-language-switch" role="group" aria-label={tr("Document language", "文档语言")}>
          <button className={docLanguage === "zh" ? "active" : ""} onClick={() => setDocLanguage("zh")} type="button">
            中文
          </button>
          <button className={docLanguage === "en" ? "active" : ""} onClick={() => setDocLanguage("en")} type="button">
            English
          </button>
        </div>
      </div>

      <div className="docs-layout">
        <nav className="docs-section-nav" aria-label={tr("API sections", "API 分组")}>
          {sections.map((section, index) => (
            <button key={section.title} className={`docs-section-button ${index === activeSectionIndex ? "active" : ""}`} onClick={() => goToSection(index)} type="button">
              <span>{section.title}</span>
            </button>
          ))}
        </nav>

        <div className="docs-reader">
          <article className="card docs-content markdown-content" dangerouslySetInnerHTML={{ __html: html }} />
          <div className="docs-pager">
            <button type="button" disabled={activeSectionIndex <= 0} onClick={() => goToSection(activeSectionIndex - 1)}>
              {tr("Previous", "上一页")}
            </button>
            <span>
              {activeSectionIndex + 1} / {sections.length}
            </span>
            <button type="button" disabled={activeSectionIndex >= sections.length - 1} onClick={() => goToSection(activeSectionIndex + 1)}>
              {tr("Next", "下一页")}
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}
