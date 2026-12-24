from src.apps.tts_text import TtsTextStreamFilter, strip_markdown_for_tts


def test_strip_markdown_for_tts_removes_citation_markers() -> None:
	text = "Revenue improved 20%[^cite_1][^cite_2], cost fell [cite_3_abc-123]. Keep normal parentheses (note)."

	cleaned = strip_markdown_for_tts(text)

	assert cleaned == "Revenue improved 20%, cost fell . Keep normal parentheses (note)."


def test_strip_markdown_for_tts_removes_visible_citation_badges() -> None:
	text = "收入增长 20%【1】，成本下降【cite_2_abcd】。结论可靠（来源：cite_3）。Source: cite_4"

	cleaned = strip_markdown_for_tts(text)

	assert cleaned == "收入增长 20%，成本下降。结论可靠。"


def test_strip_markdown_for_tts_removes_html_sup_citations() -> None:
	text = "Policy changed<sup class=\"citation-ref\">[1]</sup>, see details<span>now</span>."

	cleaned = strip_markdown_for_tts(text)

	assert cleaned == "Policy changed , see details now ."


def test_strip_markdown_for_tts_removes_source_citation_tokens() -> None:
	text = "Answer\u30101\u2020source\u3011 and more\u30104:7\u2020source\u3011 \ue200cite\ue202turn0search0\ue201 done."

	cleaned = strip_markdown_for_tts(text)

	assert cleaned == "Answer and more done."


def test_strip_markdown_for_tts_speaks_numeric_ranges_as_ranges() -> None:
	text = "约4500-2800年，海拔 1200~1600 米，日期 2026-08-12 不改。"

	cleaned = strip_markdown_for_tts(text)

	assert cleaned == "约4500到2800年，海拔 1200到1600 米，日期 2026-08-12 不改。"


def test_strip_markdown_for_tts_keeps_regular_numeric_brackets() -> None:
	text = "数组 [1, 2, 3] 有 3 个元素，版本 v[2] 只是正文。"

	cleaned = strip_markdown_for_tts(text)

	assert cleaned == "数组 1, 2, 3 有 3 个元素，版本 v2 只是正文。"


def test_tts_text_stream_filter_removes_split_citation_markers() -> None:
	stream_filter = TtsTextStreamFilter()

	parts = [
		"收入增长 20%[^",
		"cite_1_abcd]，",
		"成本下降",
		"【2】。",
	]
	cleaned = "".join(stream_filter.feed(part) for part in parts) + stream_filter.finish()

	assert cleaned == "收入增长 20%，成本下降。"


def test_tts_text_stream_filter_removes_split_html_sup_citation() -> None:
	stream_filter = TtsTextStreamFilter()

	parts = [
		"Policy changed<sup class=\"citation-ref\">",
		"[1]</sup>, see details.",
	]
	cleaned = "".join(stream_filter.feed(part) for part in parts) + stream_filter.finish()

	assert cleaned == "Policy changed, see details."


def test_tts_text_stream_filter_removes_split_source_citation_tokens() -> None:
	stream_filter = TtsTextStreamFilter()

	parts = [
		"Answer\u30101\u2020",
		"source\u3011 and ",
		"more \ue200cite\ue202turn0",
		"search0\ue201 done.",
	]
	cleaned = "".join(stream_filter.feed(part) for part in parts) + stream_filter.finish()

	assert cleaned == "Answerandmoredone."
	assert "source" not in cleaned
	assert "\u2020" not in cleaned
	assert "\ue200" not in cleaned
	assert "\ue201" not in cleaned


def test_strip_markdown_for_tts_keeps_multilingual_text() -> None:
	text = """
# 标题 Title

- **Hello 世界**
- *Hola mundo*
> こんにちは `コード`
![替代文字](image.png)
[链接文本](https://example.com)
"""

	cleaned = strip_markdown_for_tts(text)

	assert cleaned == "标题 Title Hello 世界 Hola mundo こんにちは コード 替代文字 链接文本"


def test_strip_markdown_for_tts_removes_table_and_code_fence_markers() -> None:
	text = """
```python
print("hello")
```

| Language | Content |
| --- | --- |
| English | **bold** |
"""

	cleaned = strip_markdown_for_tts(text)

	assert "```" not in cleaned
	assert "|" not in cleaned
	assert cleaned == 'print("hello") Language Content English bold'


def test_strip_markdown_for_tts_does_not_strip_non_markdown_language_symbols() -> None:
	text = "C# 和 C++ are languages, variable_name should stay."

	assert strip_markdown_for_tts(text) == text


def test_strip_markdown_for_tts_removes_urls_but_keeps_link_labels() -> None:
	text = "Read [docs](https://example.com/docs) or visit https://example.com."

	assert strip_markdown_for_tts(text) == "Read docs or visit"


def test_strip_markdown_for_tts_removes_unbalanced_emphasis_markers() -> None:
	text = "7. **Key Landmarks** ***National Stadium:** Legacy sites."

	assert strip_markdown_for_tts(text) == "Key Landmarks National Stadium: Legacy sites."


def test_strip_markdown_for_tts_removes_streaming_markdown_fragments() -> None:
	text = "## 北京\n[故宫](https://example.com) 是 **明清皇宫**，还有 `天坛` | 颐和园。"

	cleaned = strip_markdown_for_tts(text)

	assert cleaned == "北京 故宫 是 明清皇宫，还有 天坛 颐和园。"


def test_strip_markdown_for_tts_removes_dangling_streaming_link_parts() -> None:
	text = "[颐和园](https://example.com 天坛]("

	cleaned = strip_markdown_for_tts(text)

	assert cleaned == "颐和园 天坛"
