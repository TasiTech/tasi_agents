import { normalizeMarkdownForRender, renderMarkdownToHtml } from "./markdown";

export interface CitationSource {
  id: string;
  index?: number;
  type?: string;
  title?: string;
  source_name?: string;
  content?: string;
  source_highlight?: string;
  answer_highlight?: string;
  answer_highlights?: string[];
  used?: boolean;
  url?: string;
  render_url?: string;
  download_url?: string;
  doc_id?: string;
  metadata?: Record<string, unknown>;
}

interface CitationReference {
  citation: CitationSource;
  number: number;
  target: string;
}

interface CitationGroup {
  number: number;
  references: CitationReference[];
}

const citationMarkup = /<(pre|code|a)\b[^>]*>[\s\S]*?<\/\1>|<[^>]+>|\[(\^?)([A-Za-z0-9_.:-]+)\]/gi;
const sourceId = /^(?:cite|session|doc|file|web)_\w/;

export function replaceCitationMarkers(html: string, replace: (id: string, raw: string) => string): string {
  return html.replace(citationMarkup, (raw, _tag, caret, id) => (
    id && (caret || sourceId.test(id)) ? replace(id, raw) : raw
  ));
}

export function buildCitationView(content: string, sources: CitationSource[], scope: string) {
  const references = new Map<string, CitationReference>();
  if (!sources.length) return { groups: [], references };
  const exact = new Map(sources.map(source => [source.id, source]));
  const aliases = new Map<string, CitationSource | null>();
  for (const source of exact.values()) {
    const alias = /^((?:cite|session|doc|file|web)_\d+)(?:[_.:-].+)$/.exec(source.id)?.[1];
    if (alias) aliases.set(alias, aliases.has(alias) ? null : source);
  }

  const groups = new Map<string, CitationGroup>();
  const byId = new Map<string, CitationReference>();
  replaceCitationMarkers(renderMarkdownToHtml(normalizeMarkdownForRender(content)), (marker, raw) => {
    const source = exact.get(marker) || aliases.get(marker);
    if (!source) return raw;
    let reference = byId.get(source.id);
    if (!reference) {
      const meta = source.metadata || {};
      const doc = source.doc_id || meta.doc_id || meta.docId || meta.kn_doc_id;
      const url = source.url || meta.url || meta.link || meta.href || meta.source_url;
      const path = meta.source_path;
      const key = doc ? `doc:${doc}` : url ? `url:${url}` : path ? `path:${path}` : `id:${source.id}`;
      let group = groups.get(key);
      if (!group) {
        group = { number: groups.size + 1, references: [] };
        groups.set(key, group);
      }
      reference = { citation: source, number: group.number,
        target: `citation-${scope}-${group.number}-${group.references.length + 1}` };
      group.references.push(reference);
      byId.set(source.id, reference);
    }
    references.set(marker, reference);
    return raw;
  });
  return { groups: [...groups.values()], references };
}

export function citationExcerpt(source: CitationSource): string {
  if (source.type === "image_attachment") return "";
  if (source.type === "session_document" && source.metadata?.source_excerpt_verified !== true) return "";
  return source.source_highlight || source.content || "";
}
