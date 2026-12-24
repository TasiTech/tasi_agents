from __future__ import annotations

import argparse
import asyncio
import json
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import websockets


DEFAULT_URL = "ws://127.0.0.1:10706/v1/realtime"


def build_ws_url(base_url: str, model: str, user_id: str | None, session_id: str | None) -> str:
    parsed = urlparse(base_url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["model"] = model
    if user_id:
        query["user_id"] = user_id
    if session_id:
        query["session_id"] = session_id
    return urlunparse(parsed._replace(query=urlencode(query)))


def pretty_event(event: dict) -> str:
    return json.dumps(event, ensure_ascii=False, indent=2)


def extract_done_text(event: dict) -> str:
    response = event.get("response") or {}
    output = response.get("output") or []
    parts: list[str] = []
    for item in output:
        for content in item.get("content") or []:
            if content.get("type") in {"output_text", "text"} and content.get("text"):
                parts.append(str(content["text"]))
    return "".join(parts)


def parse_modalities(value: str) -> list[str]:
    modalities = [item.strip() for item in value.split(",") if item.strip()]
    return modalities or ["text"]


async def run_smoke_test(args: argparse.Namespace) -> int:
    ws_url = build_ws_url(args.url, args.model, args.user_id, args.session_id)
    final_text_parts: list[str] = []
    modalities = parse_modalities(args.modalities)

    print(f"Connecting: {ws_url}")
    async with websockets.connect(ws_url, open_timeout=args.timeout) as ws:
        session_created = json.loads(await asyncio.wait_for(ws.recv(), timeout=args.timeout))
        print("<< session.created")
        print(pretty_event(session_created))

        session_update = {
            "type": "session.update",
            "session": {
                "type": "realtime",
                "model": args.model,
                "output_modalities": modalities,
                "instructions": args.instructions,
            },
        }
        await ws.send(json.dumps(session_update, ensure_ascii=False))
        print(">> session.update")

        conversation_item = {
            "type": "conversation.item.create",
            "item": {
                "type": "message",
                "role": "user",
                "content": [{"type": "input_text", "text": args.text}],
            },
        }
        await ws.send(json.dumps(conversation_item, ensure_ascii=False))
        print(">> conversation.item.create")

        response_create = {
            "type": "response.create",
            "response": {
                "output_modalities": modalities,
            },
        }
        await ws.send(json.dumps(response_create, ensure_ascii=False))
        print(">> response.create")

        while True:
            raw_message = await asyncio.wait_for(ws.recv(), timeout=args.timeout)
            event = json.loads(raw_message)
            event_type = event.get("type", "")
            print(f"<< {event_type}")
            if args.verbose:
                print(pretty_event(event))

            if event_type in {"response.output_text.delta", "response.output_audio_transcript.delta"}:
                final_text_parts.append(str(event.get("delta") or ""))
            elif event_type == "response.done":
                done_text = extract_done_text(event)
                final_text = done_text or "".join(final_text_parts)
                print("\nFinal text:")
                print(final_text)
                return 0
            elif event_type == "error":
                print(pretty_event(event))
                return 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Smoke test for TASI GPT Realtime WebSocket API.")
    parser.add_argument("--url", default=DEFAULT_URL, help=f"WebSocket URL without query params. Default: {DEFAULT_URL}")
    parser.add_argument("--model", default="root_agent", help="TASI agent_name mapped from Realtime model.")
    parser.add_argument("--user-id", default="default_user", help="Optional TASI user_id.")
    parser.add_argument("--session-id", default="realtime-smoke-test", help="Optional TASI session_id.")
    parser.add_argument("--text", default="Hello, briefly introduce yourself.", help="Input text to send.")
    parser.add_argument("--instructions", default="Answer concisely.", help="Session instructions.")
    parser.add_argument("--modalities", default="text", help="Comma-separated output modalities, e.g. text or text,audio.")
    parser.add_argument("--timeout", type=float, default=60.0, help="Receive timeout in seconds.")
    parser.add_argument("--verbose", action="store_true", help="Print full JSON for every server event.")
    return parser.parse_args()


def main() -> int:
    return asyncio.run(run_smoke_test(parse_args()))


if __name__ == "__main__":
    raise SystemExit(main())
