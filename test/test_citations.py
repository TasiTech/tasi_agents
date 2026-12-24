import json

from src.common.citations import (
    annotate_used_citations,
    CitationTextStreamFilter,
    citations_from_kb_references,
    extract_citations_from_tool_content,
    format_kb_context,
    normalize_answer_citation_markers,
    strip_raw_citation_payload,
)


def test_kb_references_become_citable_context():
    refs = [
        {
            "content": "Alpha revenue grew 20% in 2025.",
            "metadata": {"doc_name": "Annual Report", "doc_id": "doc_1", "chunk_id": "chunk_1"},
            "score": 0.91,
        }
    ]

    citations = citations_from_kb_references(refs)
    context = format_kb_context(refs, citations)

    assert citations[0]["type"] == "kb_chunk"
    assert "doc_id" not in citations[0]
    assert citations[0]["metadata"]["doc_id"] == "doc_1"
    assert citations[0]["id"] in context
    assert "Alpha revenue grew 20%" in context


def test_tool_result_extracts_existing_citations():
    payload = {
        "items": [{"citation_id": "cite_1", "content": "ignored"}],
        "citations": [{"id": "cite_1", "type": "kb_chunk", "content": "Source text"}],
    }

    citations = extract_citations_from_tool_content(json.dumps(payload))

    assert citations == [{"id": "cite_1", "type": "kb_chunk", "content": "Source text"}]


def test_existing_citations_keep_duplicate_source_fields_in_metadata():
    payload = {
        "citations": [
            {
                "id": "cite_1",
                "type": "kb_chunk",
                "title": "Annual Report",
                "doc_id": "doc_1",
                "chunk_id": "chunk_1",
                "content": "Source text",
                "metadata": {"doc_name": "Annual Report", "doc_id": "doc_1", "chunk_id": "chunk_1"},
            }
        ]
    }

    citations = extract_citations_from_tool_content(json.dumps(payload))

    assert "title" not in citations[0]
    assert "doc_id" not in citations[0]
    assert "chunk_id" not in citations[0]
    assert citations[0]["metadata"]["doc_id"] == "doc_1"


def test_annotate_used_citations_adds_answer_highlight():
    citations = [{"id": "cite_1", "content": "Source text"}]

    annotated = annotate_used_citations("The KPI improved by 20%.[^cite_1]", citations)

    assert annotated[0]["used"] is True
    assert annotated[0]["answer_highlight"] == "The KPI improved by 20%."


def test_annotate_used_citations_handles_consecutive_markers():
    citations = [{"id": "cite_1"}, {"id": "cite_2"}]

    annotated = annotate_used_citations("Composite casting was used.[^cite_2][^cite_1]", citations)

    assert annotated[0]["answer_highlights"] == ["Composite casting was used."]
    assert annotated[1]["answer_highlights"] == ["Composite casting was used."]


def test_normalize_answer_citation_markers_expands_short_ids():
    citations = [{"id": "cite_4_1c2a5968", "index": 4}]

    normalized = normalize_answer_citation_markers("Jinci has three treasures.[^cite_4]", citations)
    annotated = annotate_used_citations(normalized, citations)

    assert normalized == "Jinci has three treasures.[^cite_4_1c2a5968]"
    assert annotated[0]["used"] is True
    assert annotated[0]["answer_highlight"] == "Jinci has three treasures."


def test_generic_web_tool_result_becomes_webpage_citation():
    payload = {"results": [{"title": "Example", "url": "https://example.com/a", "snippet": "Source snippet"}]}

    citations = extract_citations_from_tool_content(json.dumps(payload))

    assert citations[0]["type"] == "webpage"
    assert "url" not in citations[0]
    assert citations[0]["metadata"]["url"] == "https://example.com/a"
    assert citations[0]["source_highlight"] == "Source snippet"


def test_strip_raw_citation_payload_removes_citation_json_from_answer_text():
    text = 'Answer text. [{"id": "cite_1", "index": 1, "type": "kb_chunk"}]'

    cleaned, removed = strip_raw_citation_payload(text)

    assert removed is True
    assert cleaned == "Answer text."


def test_citation_text_stream_filter_suppresses_split_citation_payload():
    stream_filter = CitationTextStreamFilter(tail_size=16)
    emitted = [
        stream_filter.feed("Answer text. "),
        stream_filter.feed('[{"id"'),
        stream_filter.feed(': "cite_1", "index": 1}]'),
        stream_filter.finish(),
    ]

    assert "".join(emitted) == "Answer text."


def test_citation_text_stream_filter_emits_plain_text_without_tail_delay():
    stream_filter = CitationTextStreamFilter()

    assert stream_filter.feed("根据") == "根据"
    assert stream_filter.finish() == ""


def test_citation_text_stream_filter_releases_false_alarm_bracket():
    stream_filter = CitationTextStreamFilter()

    assert stream_filter.feed("[") == ""
    assert stream_filter.feed("not a citation") == "[not a citation"
    assert stream_filter.finish() == ""


def test_citation_text_stream_filter_holds_labeled_split_citation_payload():
    stream_filter = CitationTextStreamFilter()
    emitted = [
        stream_filter.feed("Answer text.\nReferences"),
        stream_filter.feed(': [{"id"'),
        stream_filter.feed(': "cite_1", "index": 1}]'),
        stream_filter.finish(),
    ]

    assert "".join(emitted) == "Answer text."
