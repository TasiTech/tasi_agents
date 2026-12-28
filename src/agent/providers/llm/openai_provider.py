from __future__ import annotations

import json
import time
import requests
from urllib.parse import urlsplit

from typing import Any, Generator, Optional
from src.common import logger
from src.common.config import LLM_GENERATION_LIMITS
from src.common.model_logging import summarize_model_request
from .base import BaseLLMProvider
from .dsml import ToolCallFormatError, ToolCallMarkupFilter, permitted_functions
from .response import ProviderResponse


class OpenAIProvider(BaseLLMProvider):
    endpoint_path = "/chat/completions"
    supports_tool_choice = True
    AUXILIARY_TIMEOUT_SECONDS = 6.0

    def chat_completion(
        self,
        *,
        messages: list[dict[str, Any]],
        stream: bool,
        tools: Optional[list[dict[str, Any]]] = None,
        tool_choice: Optional[str] = None,
        response_format: Optional[dict[str, Any]] = None,
        timeout: Optional[float] = None,
        **kwargs: Any,
    ) -> Any:
        kwargs.pop("max_tokens", None)
        reasoning_enabled = kwargs.pop("reasoning_enabled", None)
        auxiliary = kwargs.pop("auxiliary", False) is True and not stream
        payload = {
            "model": self.model_name,
            "messages": self._normalize_messages(messages),
            "stream": stream,
        }
        if tools:
            payload["tools"] = tools
            if self.supports_tool_choice and tool_choice is not None:
                payload["tool_choice"] = tool_choice
        if response_format is not None:
            if self.supports_response_format:
                payload["response_format"] = response_format
            else:
                logger.info(
                    "Skipping response_format for model %s because supports_response_format=false",
                    self.model_name,
                )
        payload.update(
            {
                key: value
                for key, value in self.config.get("extra_body", {}).items()
                if key != "max_tokens"
            }
        )
        generation = self.config.get("generation")
        if isinstance(generation, dict):
            payload.update({key: generation[key] for key in LLM_GENERATION_LIMITS if generation.get(key) is not None})
        payload.update(self._reasoning_mode_payload(reasoning_enabled))
        payload.update({key: value for key, value in kwargs.items() if value is not None})
        payload.pop("max_tokens", None)
        if stream and urlsplit(self.base_url).hostname == "api.openai.com":
            payload.setdefault("stream_options", {"include_usage": True})
        elif not stream:
            payload.pop("stream_options", None)

        request_timeout = self._resolve_request_timeout(timeout, stream=stream)
        if auxiliary:
            request_timeout = min(request_timeout or self.AUXILIARY_TIMEOUT_SECONDS, self.AUXILIARY_TIMEOUT_SECONDS)
        response = self._post_with_retries(
            payload=payload,
            stream=stream,
            timeout=request_timeout,
            **({"retry": False} if auxiliary else {}),
        )

        allowed = permitted_functions(tools, tool_choice)
        if allowed:
            allowed &= permitted_functions(payload.get("tools"), payload.get("tool_choice"))
        if stream:
            return self._stream_response(response, allowed)
        payload_json = response.json()
        logger.info(
            "LLM non-stream response body received model=%s choices=%s usage_present=%s",
            self.model_name,
            len(payload_json.get("choices", []) or []) if isinstance(payload_json, dict) else "n/a",
            bool(payload_json.get("usage")) if isinstance(payload_json, dict) else False,
        )
        for choice in payload_json.get("choices") or ():
            message = choice.get("message")
            if message and message.get("content"):
                ToolCallMarkupFilter(allowed).update(choice, message, final=True)
        return ProviderResponse.from_payload(payload_json)

    def _reasoning_mode_payload(self, reasoning_enabled: Any) -> dict[str, Any]:
        if reasoning_enabled is None:
            return {}

        enabled = bool(reasoning_enabled)
        reasoning_config = self.config.get("reasoning") or self.config.get("thinking")
        if isinstance(reasoning_config, dict):
            key = "enabled" if enabled else "disabled"
            configured_payload = reasoning_config.get(key)
            if isinstance(configured_payload, dict):
                return {
                    payload_key: payload_value
                    for payload_key, payload_value in configured_payload.items()
                    if payload_value is not None
                }

        return self._default_reasoning_mode_payload(enabled)

    def _default_reasoning_mode_payload(self, enabled: bool) -> dict[str, Any]:
        if not self._supports_enable_thinking_flag():
            logger.info(
                "Skipping reasoning_enabled=%s for model %s because no reasoning payload mapping is configured.",
                enabled,
                self.model_name,
            )
            return {}

        return {"enable_thinking": enabled}

    def _supports_enable_thinking_flag(self) -> bool:
        if self.config.get("supports_enable_thinking") is True:
            return True
        vendor = str(self.config.get("vendor", "")).lower()
        if vendor in {"qwen", "dashscope", "aliyun", "alibaba"}:
            return True
        model_name = str(self.model_name).lower()
        base_url = str(self.base_url).lower()
        return "qwen" in model_name or "dashscope" in base_url or "aliyuncs" in base_url

    def _build_url(self) -> str:
        base_url = self._normalize_chat_completions_url(self.base_url)
        if base_url.endswith("/chat/completions"):
            return base_url
        return f"{base_url}{self.endpoint_path}"

    @staticmethod
    def _normalize_chat_completions_url(base_url: str) -> str:
        url = str(base_url or "").rstrip("/")
        if url.endswith("/chat/completions"):
            return url
        if url.endswith("/completions"):
            return url[: -len("/completions")].rstrip("/")
        return url

    def _build_headers(self) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            **self.config.get("headers", {}),
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _post_with_retries(
        self,
        *,
        payload: dict[str, Any],
        stream: bool,
        timeout: Optional[float],
        retry: bool = True,
    ) -> requests.Response:
        last_error: Exception | None = None
        attempts = self.max_retries + 1 if retry else 1
        dropped_response_format = False

        for attempt in range(attempts):
            try:
                request_started_at = time.monotonic()
                endpoint = self._build_url()
                logger.info(
                    "Starting LLM request model=%s endpoint=%s stream=%s attempt=%s/%s message_count=%s tool_count=%s timeout=%s request_params=%s",
                    self.model_name,
                    endpoint,
                    stream,
                    attempt + 1,
                    attempts,
                    len(payload.get("messages", [])),
                    len(payload.get("tools", []) or []),
                    timeout,
                    summarize_model_request(payload),
                )
                response = requests.post(
                    endpoint,
                    headers=self._build_headers(),
                    json=payload,
                    timeout=timeout,
                    stream=stream,
                )
                response_headers = getattr(response, "headers", {}) or {}
                logger.info(
                    "LLM response headers received model=%s status=%s elapsed=%.2fs content_type=%s request_id=%s",
                    self.model_name,
                    response.status_code,
                    time.monotonic() - request_started_at,
                    response_headers.get("content-type", ""),
                    response_headers.get("x-request-id")
                    or response_headers.get("x-request_id")
                    or response_headers.get("request-id")
                    or "",
                )
                if response.status_code in self.retry_status_codes and attempt + 1 < attempts:
                    logger.warning(
                        "LLM request got retryable status %s for model %s (attempt %s/%s). Retrying.",
                        response.status_code,
                        self.model_name,
                        attempt + 1,
                        attempts,
                    )
                    self._sleep_before_retry(attempt)
                    continue

                self._raise_for_status(response)
                return response
            except (requests.Timeout, requests.ConnectionError) as exc:
                last_error = exc
                logger.warning(
                    "LLM request did not receive response headers model=%s stream=%s attempt=%s/%s elapsed=%.2fs timeout=%s error=%s: %s",
                    self.model_name,
                    stream,
                    attempt + 1,
                    attempts,
                    time.monotonic() - request_started_at,
                    timeout,
                    exc.__class__.__name__,
                    exc,
                )
                if (
                    attempt + 1 < attempts
                    and "response_format" in payload
                    and self.retry_without_response_format_on_timeout
                    and not dropped_response_format
                ):
                    payload = dict(payload)
                    payload.pop("response_format", None)
                    dropped_response_format = True
                    logger.warning(
                        "LLM request for model %s timed out with response_format enabled; retrying without response_format.",
                        self.model_name,
                    )
                    continue
                if attempt + 1 >= attempts:
                    break
                logger.warning(
                    "LLM request failed with %s for model %s (attempt %s/%s). Retrying.",
                    exc.__class__.__name__,
                    self.model_name,
                    attempt + 1,
                    attempts,
                )
                self._sleep_before_retry(attempt)
            except RuntimeError as exc:
                last_error = exc
                if not self._is_retryable_runtime_error(exc) or attempt + 1 >= attempts:
                    raise
                logger.warning(
                    "LLM request hit retryable server error for model %s (attempt %s/%s). Retrying.",
                    self.model_name,
                    attempt + 1,
                    attempts,
                )
                self._sleep_before_retry(attempt)

        if last_error is not None:
            raise RuntimeError(
                f"LLM request failed after {attempts} attempts for model {self.model_name}: {last_error}"
            ) from last_error
        raise RuntimeError(f"LLM request failed after {attempts} attempts for model {self.model_name}.")

    def _sleep_before_retry(self, attempt: int) -> None:
        delay = self._retry_delay_for_attempt(attempt)
        if delay > 0:
            time.sleep(delay)

    def _is_retryable_runtime_error(self, exc: RuntimeError) -> bool:
        message = str(exc)
        return any(f"status {code}" in message for code in self.retry_status_codes)

    def _stream_response(
        self, response: requests.Response, allowed: set[str] | None = None,
    ) -> Generator[ProviderResponse, None, None]:
        response.encoding = "utf-8"
        markup_filters: dict[int, ToolCallMarkupFilter] = {}
        stream_started_at = time.monotonic()
        first_payload_at: float | None = None
        payload_count = 0
        yielded_count = 0
        content_chunk_count = 0
        reasoning_chunk_count = 0
        tool_call_chunk_count = 0
        first_content_at: float | None = None
        first_reasoning_at: float | None = None
        first_tool_call_at: float | None = None
        finish_reasons: dict[str, int] = {}
        logger.info("Streaming response started for model=%s", self.model_name)
        for raw_line in response.iter_lines(decode_unicode=False):
            #logger.debug(f"Received raw stream line: {raw_line}")
            if not raw_line:
                continue
            try:
                line = raw_line.decode("utf-8")
            except UnicodeDecodeError:
                line = raw_line.decode("utf-8", errors="replace")
            except Exception:
                line = str(raw_line)
            if not line:
                continue
            line = line.strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                # Some compatible servers omit the final stop delta.
                remaining = []
                for index, decoder in markup_filters.items():
                    if decoder.parts or decoder.prefix or decoder.rejected_call:
                        choice = {"index": index, "delta": {}, "finish_reason": "stop"}
                        decoder.update(choice, choice["delta"], final=True)
                        remaining.append(choice)
                if remaining:
                    yield ProviderResponse.from_payload({"choices": remaining})
                logger.info(
                    "Streaming response finished for model=%s total_elapsed=%.2fs first_payload_latency=%s payloads=%s yielded=%s reasoning_chunks=%s content_chunks=%s tool_call_chunks=%s finish_reasons=%s",
                    self.model_name,
                    time.monotonic() - stream_started_at,
                    f"{(first_payload_at - stream_started_at):.2f}s" if first_payload_at is not None else "n/a",
                    payload_count,
                    yielded_count,
                    reasoning_chunk_count,
                    content_chunk_count,
                    tool_call_chunk_count,
                    finish_reasons,
                )
                break
            payload_count += 1
            if first_payload_at is None:
                first_payload_at = time.monotonic()
                logger.info(
                    "First streaming payload received for model=%s after %.2fs",
                    self.model_name,
                    first_payload_at - stream_started_at,
                )
            payload = json.loads(data)
            choices = payload.get("choices", []) or []
            if payload_count == 1:
                logger.info(
                    "First streaming payload details model=%s choices=%s usage_present=%s keys=%s",
                    self.model_name,
                    len(choices),
                    bool(payload.get("usage")),
                    sorted(payload.keys()),
                )
            for position, choice in enumerate(choices):
                index = choice.get("index", position)
                delta = choice.get("delta")
                if delta is None:
                    delta = choice["delta"] = {}
                if delta.get("reasoning_content"):
                    reasoning_chunk_count += 1
                    if first_reasoning_at is None:
                        first_reasoning_at = time.monotonic()
                        logger.info(
                            "First reasoning delta received for model=%s after %.2fs",
                            self.model_name,
                            first_reasoning_at - stream_started_at,
                        )
                if index not in markup_filters:
                    markup_filters[index] = ToolCallMarkupFilter(allowed or set())
                final = bool(choice.get("finish_reason"))
                markup_filters[index].update(choice, delta, final=final)
                if final:
                    del markup_filters[index]
                if delta.get("content"):
                    content_chunk_count += 1
                    if first_content_at is None:
                        first_content_at = time.monotonic()
                        logger.info(
                            "First content delta received for model=%s after %.2fs",
                            self.model_name,
                            first_content_at - stream_started_at,
                        )
                if delta.get("tool_calls"):
                    tool_call_chunk_count += 1
                    if first_tool_call_at is None:
                        first_tool_call_at = time.monotonic()
                        logger.info(
                            "First tool call delta received for model=%s after %.2fs",
                            self.model_name,
                            first_tool_call_at - stream_started_at,
                        )
                finish_reason = choice.get("finish_reason")
                if finish_reason:
                    finish_reasons[finish_reason] = finish_reasons.get(finish_reason, 0) + 1
            if (len(choices) == 1 and not payload.get("usage")
                    and not choices[0].get("finish_reason") and choices[0].get("delta") == {"content": ""}):
                # A withheld marker or argument is not a user-visible stream event.
                continue
            if not payload.get("choices") and not payload.get("usage"):
                logger.debug("Skipping empty streaming payload: %s", payload)
                continue
            yielded_count += 1
            if yielded_count == 1 or yielded_count % 50 == 0:
                logger.info(
                    "Streaming progress model=%s yielded=%s reasoning_chunks=%s content_chunks=%s tool_call_chunks=%s elapsed=%.2fs",
                    self.model_name,
                    yielded_count,
                    reasoning_chunk_count,
                    content_chunk_count,
                    tool_call_chunk_count,
                    time.monotonic() - stream_started_at,
                )
            yield ProviderResponse.from_payload(payload)
        else:
            if any(decoder.allowed and not decoder.native and (decoder.parts or decoder.interrupted_marker)
                   for decoder in markup_filters.values()):
                raise ToolCallFormatError("Model tool call stream ended unexpectedly")

    @staticmethod
    def _response_error_detail(response: requests.Response) -> str:
        raw_text = ""
        try:
            raw_text = response.content.decode("utf-8", errors="replace")
        except Exception:
            raw_text = response.text
        if not raw_text:
            raw_text = response.text

        try:
            payload = json.loads(raw_text)
        except Exception:
            return raw_text

        error = payload.get("error") if isinstance(payload, dict) else None
        if isinstance(error, dict):
            message = error.get("message")
            request_id = payload.get("request_id") or error.get("request_id")
            if message and request_id:
                return f"{message} (request_id={request_id})"
            if message:
                return str(message)
        return json.dumps(payload, ensure_ascii=False)

    @classmethod
    def _raise_for_status(cls, response: requests.Response) -> None:
        try:
            response.raise_for_status()
        except requests.HTTPError as exc:
            detail = cls._response_error_detail(response)
            raise RuntimeError(f"LLM request failed with status {response.status_code}: {detail}") from exc
