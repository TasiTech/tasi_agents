import { renderToStaticMarkup } from "react-dom/server";
import { createElement } from "react";
import { describe, expect, it } from "vitest";
import { CitationList, MessageTimeline } from "../src/pages/ChatPage";
import { buildCitationView } from "../src/utils/chatCitations";

const tr = (_english: string, chinese: string) => chinese;
const sources = [
  { id: "session_1_road", type: "session_document", metadata: { filename: "roads.txt", doc_id: "road", source_excerpt_verified: true }, source_highlight: "Keep distance." },
  { id: "session_2_other", type: "image_attachment", metadata: { filename: "unrelated.png", doc_id: "other" }, content: "Unrelated" },
  { id: "file_1_road", type: "session_document", metadata: { filename: "roads.txt", doc_id: "road", start_line: 4, source_excerpt_verified: true }, source_highlight: "Brake gently." },
];

describe("chat citations", () => {
  it("keeps one card for a cited file and links each marker to its exact passage", () => {
    const content = "Increase distance.[^session_1_road]\nBrake gently.[^file_1_road]\n`[^session_2_other]`";
    const props = { citations: sources, content, tr, userId: "alice", baseUrl: "/api" };
    const text = renderToStaticMarkup(createElement(MessageTimeline, { ...props, citationScope: "turn-b" }));
    const list = renderToStaticMarkup(createElement(CitationList, { ...props, scope: "turn-b" }));

    expect(text).toContain('href="#citation-turn-b-1-1"');
    expect(text).toContain('href="#citation-turn-b-1-2"');
    expect(text).toContain("<code>[^session_2_other]</code>");
    expect(list.match(/<details/g)).toHaveLength(1);
    expect(list).not.toContain("unrelated.png");
    expect(list).toContain('id="citation-turn-b-1-2"');
    expect(list).toContain("Keep distance.");
    expect(list).toContain("第 4 行起");
    expect(list).toContain("Brake gently.");
    expect(list).toContain("doc_id=road");
  });

  it("leaves ambiguous or missing evidence unresolved and never displays legacy mixed text as an excerpt", () => {
    const content = "Current message [^cite_1]. No match [^session_9_unknown]. Old source [^session_1_road].";
    const legacy = { ...sources[0], metadata: { filename: "roads.txt", doc_id: "road" }, source_highlight: "All mixed files" };
    const items = [legacy, { id: "cite_1_a" }, { id: "cite_1_b" }];
    const view = buildCitationView(content, items, "history");
    expect([...view.references.keys()]).toEqual(["session_1_road"]);
    const props = { citations: items, content, tr, userId: "alice", baseUrl: "" };
    const text = renderToStaticMarkup(createElement(MessageTimeline, { ...props, citationScope: "history" }));
    const list = renderToStaticMarkup(createElement(CitationList, { ...props, scope: "history" }));
    expect(text.match(/来源未匹配/g)).toHaveLength(2);
    expect(list).toContain("roads.txt");
    expect(list).not.toContain("All mixed files");
  });
});
