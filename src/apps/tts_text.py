import re


_FENCE_LINE_RE = re.compile(r"^\s*(`{3,}|~{3,}).*$", re.MULTILINE)
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_HTML_TAG_RE = re.compile(r"</?[^>\n]+>")
_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\([^)]+\)")
_CITATION_MARK_RE = re.compile(r"\[(?:\^[A-Za-z0-9_.:-]+|cite[A-Za-z0-9_.:-]*)\]")
_STANDALONE_NUMERIC_CITATION_RE = re.compile(r"^\s*\[\s*\d{1,3}\s*\]\s*$")
_CITATION_SUP_RE = re.compile(r"<sup\b[^>]*>.*?</sup>", re.IGNORECASE | re.DOTALL)
_CITATION_EVENT_RE = re.compile(r"\ue200[^\ue201]*\ue201")
_CITATION_FULLWIDTH_RE = re.compile(
	r"\u3010\s*(?:"
	r"\d{1,3}(?:[：:,-]\d{1,4})?"
	r"|[A-Za-z0-9_.:-]*(?:cite|source|ref|turn|file)[A-Za-z0-9_.:-]*"
	r"|\^[A-Za-z0-9_.:-]+"
	r")(?:\s*[\u2020\u00b7|][^\u3011]*)?\s*\u3011",
	re.IGNORECASE,
)
_CITATION_PAREN_RE = re.compile(
	r"[\(（]\s*(?:引用|引用来源|溯源|来源|source|citation|ref(?:erence)?)[：:\s#-]*"
	r"(?:\d{1,3}|[A-Za-z]*cite[A-Za-z0-9_.:-]*|\^[A-Za-z0-9_.:-]+)\s*[\)）]",
	re.IGNORECASE,
)
_CITATION_LABEL_RE = re.compile(
	r"(?:引用|引用来源|溯源|来源|source|citation|ref(?:erence)?)[：:\s#-]*"
	r"(?:\d{1,3}|[A-Za-z]*cite[A-Za-z0-9_.:-]*|\^[A-Za-z0-9_.:-]+)",
	re.IGNORECASE,
)
_TRAILING_NUMERIC_CITATION_RE = re.compile(r"(?<=[\u4e00-\u9fff。，、；;,.!?！？])\s*\[\s*\d{1,3}\s*\]")
_INLINE_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_REFERENCE_LINK_RE = re.compile(r"\[([^\]]+)\]\[[^\]]*\]")
_AUTOLINK_URL_RE = re.compile(r"<https?://[^>\s]+>")
_NAKED_URL_RE = re.compile(r"https?://\S+")
_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+", re.MULTILINE)
_BLOCKQUOTE_RE = re.compile(r"^\s{0,3}>\s?", re.MULTILINE)
_LIST_MARKER_RE = re.compile(r"^\s*(?:[-+*]|\d+[\.)]|[A-Za-z][\.)])\s+", re.MULTILINE)
_TASK_MARKER_RE = re.compile(r"\[[ xX]\]\s*")
_TABLE_SEPARATOR_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$", re.MULTILINE)
_INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
_ESCAPED_MARKDOWN_RE = re.compile(r"\\([\\`*_{}\[\]()#+\-.!|>~])")
_RESIDUAL_EMPHASIS_MARKER_RE = re.compile(r"(?<!\w)[*_~]+|[*_~]+(?!\w)")
_DANGLING_LINK_RE = re.compile(r"!?\[|\]\(|\]")
_EMPTY_MARKDOWN_PARENS_RE = re.compile(r"\(\s*\)")
_RESIDUAL_CODE_MARKER_RE = re.compile(r"`+")
_RESIDUAL_HEADING_MARKER_RE = re.compile(r"(?<!\w)#{1,6}(?=\s|$)")
_RESIDUAL_TABLE_MARKER_RE = re.compile(r"\|+")
_NUMERIC_RANGE_RE = re.compile(r"(?<![\d-])(\d+(?:\.\d+)?)\s*[-\u2013\u2014~\uff5e]\s*(\d+(?:\.\d+)?)(?![\d-])")
_WHITESPACE_RE = re.compile(r"\s+")
_PARTIAL_LABEL_CITATION_RE = re.compile(
	r"(?:引用|引用来源|溯源|来源|source|citation|ref(?:erence)?)[：:\s#-]*"
	r"(?:\d{0,3}|[A-Za-z]*cite[A-Za-z0-9_.:-]*|\^[A-Za-z0-9_.:-]*)$",
	re.IGNORECASE,
)

_EMPHASIS_PATTERNS = (
	re.compile(r"\*\*\*([^*\n]+?)\*\*\*"),
	re.compile(r"___([^_\n]+?)___"),
	re.compile(r"\*\*([^*\n]+?)\*\*"),
	re.compile(r"__([^_\n]+?)__"),
	re.compile(r"~~([^~\n]+?)~~"),
	re.compile(r"(?<!\*)\*([^*\n]+?)\*(?!\*)"),
	re.compile(r"(?<!\w)_([^_\n]+?)_(?!\w)"),
)


def strip_markdown_for_tts(text: object) -> str:
	"""Return display text stripped of Markdown syntax before sending it to TTS."""
	if text is None:
		return ""

	cleaned = str(text).replace("\r\n", "\n").replace("\r", "\n")
	if _STANDALONE_NUMERIC_CITATION_RE.match(cleaned):
		return ""
	cleaned = _HTML_COMMENT_RE.sub(" ", cleaned)
	cleaned = _FENCE_LINE_RE.sub(" ", cleaned)
	cleaned = _IMAGE_RE.sub(r"\1", cleaned)
	cleaned = _CITATION_EVENT_RE.sub("", cleaned)
	cleaned = _CITATION_SUP_RE.sub(" ", cleaned)
	cleaned = _CITATION_MARK_RE.sub("", cleaned)
	cleaned = _CITATION_FULLWIDTH_RE.sub("", cleaned)
	cleaned = _CITATION_PAREN_RE.sub("", cleaned)
	cleaned = _CITATION_LABEL_RE.sub("", cleaned)
	cleaned = _TRAILING_NUMERIC_CITATION_RE.sub("", cleaned)
	cleaned = _INLINE_LINK_RE.sub(r"\1", cleaned)
	cleaned = _REFERENCE_LINK_RE.sub(r"\1", cleaned)
	cleaned = _AUTOLINK_URL_RE.sub(" ", cleaned)
	cleaned = _NAKED_URL_RE.sub(" ", cleaned)
	cleaned = _HTML_TAG_RE.sub(" ", cleaned)
	cleaned = _HEADING_RE.sub("", cleaned)
	cleaned = _BLOCKQUOTE_RE.sub("", cleaned)
	cleaned = _LIST_MARKER_RE.sub("", cleaned)
	cleaned = _TASK_MARKER_RE.sub("", cleaned)
	cleaned = _TABLE_SEPARATOR_RE.sub(" ", cleaned)
	cleaned = _INLINE_CODE_RE.sub(r"\1", cleaned)
	for pattern in _EMPHASIS_PATTERNS:
		cleaned = pattern.sub(r"\1", cleaned)
	cleaned = _ESCAPED_MARKDOWN_RE.sub(r"\1", cleaned)
	cleaned = _DANGLING_LINK_RE.sub("", cleaned)
	cleaned = _EMPTY_MARKDOWN_PARENS_RE.sub(" ", cleaned)
	cleaned = _RESIDUAL_CODE_MARKER_RE.sub("", cleaned)
	cleaned = _RESIDUAL_HEADING_MARKER_RE.sub("", cleaned)
	cleaned = _RESIDUAL_TABLE_MARKER_RE.sub(" ", cleaned)
	cleaned = _RESIDUAL_EMPHASIS_MARKER_RE.sub("", cleaned)

	lines = []
	for line in cleaned.split("\n"):
		stripped = line.strip()
		if not stripped:
			continue
		if "|" in stripped and stripped.count("|") >= 2:
			stripped = " ".join(part.strip() for part in stripped.strip("|").split("|") if part.strip())
		lines.append(stripped)

	cleaned = " ".join(lines)
	cleaned = cleaned.replace("```", " ").replace("~~~", " ")
	cleaned = _NUMERIC_RANGE_RE.sub(r"\1到\2", cleaned)
	cleaned = _WHITESPACE_RE.sub(" ", cleaned)
	return cleaned.strip()


class TtsTextStreamFilter:
	"""Strip Markdown for TTS while holding partial citation markers across chunks."""

	def __init__(self, tail_size: int = 160) -> None:
		self._pending = ""
		self._tail_size = max(32, tail_size)

	def feed(self, text: object) -> str:
		if text is None:
			return ""
		self._pending += str(text)
		emit, hold = self._split_emit_hold(self._pending)
		self._pending = hold
		return strip_markdown_for_tts(emit)

	def finish(self) -> str:
		emit = self._pending
		self._pending = ""
		return strip_markdown_for_tts(emit)

	def _split_emit_hold(self, text: str) -> tuple[str, str]:
		hold_start = self._partial_citation_start(text)
		if hold_start is None:
			return text, ""
		return text[:hold_start], text[hold_start:]

	def _partial_citation_start(self, text: str) -> int | None:
		tail_offset = max(0, len(text) - self._tail_size)
		tail = text[tail_offset:]
		lowered_tail = tail.lower()
		candidates: list[int] = []

		for opener, closer in (("[", "]"), ("【", "】")):
			index = tail.rfind(opener)
			if index >= 0 and closer not in tail[index:]:
				suffix = tail[index:]
				if opener == "【" or re.match(r"\[(?:\^?[A-Za-z0-9_.:-]*|cite[A-Za-z0-9_.:-]*|\d{0,3})$", suffix, re.IGNORECASE):
					candidates.append(tail_offset + index)

		for opener, closer in (("(", ")"), ("（", "）")):
			index = tail.rfind(opener)
			if index >= 0 and closer not in tail[index:] and _PARTIAL_LABEL_CITATION_RE.search(tail[index + 1:]):
				candidates.append(tail_offset + index)

		sup_index = lowered_tail.rfind("<sup")
		if sup_index >= 0 and "</sup>" not in lowered_tail[sup_index:]:
			candidates.append(tail_offset + sup_index)

		citation_event_index = tail.rfind("\ue200")
		if citation_event_index >= 0 and "\ue201" not in tail[citation_event_index:]:
			candidates.append(tail_offset + citation_event_index)

		label_match = _PARTIAL_LABEL_CITATION_RE.search(tail)
		if label_match:
			candidates.append(tail_offset + label_match.start())

		return min(candidates) if candidates else None
