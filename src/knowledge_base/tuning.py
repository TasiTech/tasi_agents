"""Retrieval settings and bounded results for knowledge base comparisons."""

import hashlib
import json
import unicodedata
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints


class TuningOptions(BaseModel):
    retrieval_type: Literal["rt_keyword", "rt_vector", "rt_hybrid", "rt_regex"] = "rt_hybrid"
    top_k: int = Field(default=5, ge=1, le=10)
    retrieval_threshold: float = Field(default=0.1, ge=-1, allow_inf_nan=False)
    doc_version: str = Field(default="", max_length=128)


class TuningCase(BaseModel):
    query: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=400)]
    expected_text: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] = ""


class TuningHit(BaseModel):
    text: str
    document: str
    doc_version: str


class TuningCaseResult(BaseModel):
    case: TuningCase
    first_match: int | None
    elapsed_ms: int
    hits: list[TuningHit]


class TuningRun(BaseModel):
    options: TuningOptions
    results: list[TuningCaseResult]
    labeled_count: int
    matched_count: int


class TuningBaseline(BaseModel):
    id: str
    captured_at: datetime
    run: TuningRun


def baseline_key(user_id: str, kb_id: str) -> str:
    pair = json.dumps([user_id, kb_id], ensure_ascii=False).encode()
    return "kb:tuning_baseline:v1:" + hashlib.sha256(pair).hexdigest()


def _comparable_text(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def summarize_case(case: TuningCase, rows: list[dict], elapsed_ms: int) -> TuningCaseResult:
    expected = _comparable_text(case.expected_text)
    first_match = None
    hits = []
    for rank, row in enumerate(rows, start=1):
        text = str(row.get("content") or row.get("text") or row.get("snippet") or "")
        if expected and first_match is None and expected in _comparable_text(text):
            first_match = rank
        metadata = row.get("metadata")
        if not isinstance(metadata, dict):
            metadata = {}
        document = metadata.get("doc_name") or metadata.get("filename") or metadata.get("kn_doc_id") or row.get("title") or ""
        hits.append(TuningHit(
            text=text[:500],
            document=str(document)[:200],
            doc_version=str(metadata.get("doc_version") or "")[:128],
        ))
    return TuningCaseResult(case=case, first_match=first_match, elapsed_ms=elapsed_ms, hits=hits)
