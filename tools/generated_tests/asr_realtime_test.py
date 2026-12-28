#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""qwen3-asr-flash-realtime 实时流式识别测试脚本。

走的是阿里百炼 Realtime WebSocket 协议（与 src/audio/ali_qwen_stream_asr_client.py 一致）：
  连接 wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3-asr-flash-realtime
  -> session.update（pcm / 16000 / server_vad）
  -> 按实时节奏 input_audio_buffer.append 发送 16k 单声道 16bit PCM
  -> 收 conversation.item.input_audio_transcription.text（中间结果）
         conversation.item.input_audio_transcription.completed（最终结果）
  -> session.finish

用法：
  python tools/asr_realtime_test.py --audio sample.wav
  python tools/asr_realtime_test.py --audio sample.wav --no-vad --language zh
  python tools/asr_realtime_test.py --mic 5
  python tools/asr_realtime_test.py --audio sample.wav --fast        # 不按实时节奏发，测服务端上限
  python tools/asr_realtime_test.py --audio sample.wav -v            # 打印原始事件

依赖：websocket-client、PyYAML（读 config/config.yaml）。麦克风模式另需 sounddevice + numpy。
默认从仓库 config/config.yaml 的 asr 段读 api_key / model / base_url，可用参数或
环境变量 DASHSCOPE_API_KEY 覆盖。
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import uuid
import wave
from pathlib import Path

try:
    import websocket  # websocket-client
except ImportError:  # pragma: no cover
    print("缺少依赖 websocket-client：pip install websocket-client", file=sys.stderr)
    raise SystemExit(2)


DEFAULT_BASE_URL = "wss://dashscope.aliyuncs.com/api-ws/v1/realtime"
DEFAULT_MODEL = "qwen3-asr-flash-realtime"
TARGET_RATE = 16000


def find_default_config() -> Path:
    """从脚本位置向上找仓库的 config/config.yaml，找不到就退回 <repo>/config/config.yaml。"""
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "config" / "config.yaml"
        if candidate.is_file():
            return candidate
    return here.parent.parent / "config" / "config.yaml"


def load_asr_config(config_path: Path) -> dict:
    """从 config.yaml 读 asr 段；读不到就返回空 dict。"""
    if not config_path.is_file():
        return {}
    try:
        import yaml  # PyYAML
    except ImportError:
        print("未安装 PyYAML，跳过 config.yaml，改用命令行参数/环境变量。", file=sys.stderr)
        return {}
    try:
        with config_path.open(encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
        asr = data.get("asr")
        return asr if isinstance(asr, dict) else {}
    except Exception as exc:  # noqa: BLE001 - 配置问题不应该让脚本起不来
        print(f"读取 {config_path} 失败：{exc}", file=sys.stderr)
        return {}


def resample_pcm16(pcm: bytes, src_rate: int, dst_rate: int) -> bytes:
    """16bit 单声道线性插值重采样（够测试用，不依赖 numpy）。"""
    if src_rate == dst_rate:
        return pcm
    import array

    src = array.array("h")
    src.frombytes(pcm)
    n_src = len(src)
    if n_src == 0:
        return b""
    n_dst = max(1, int(round(n_src * dst_rate / src_rate)))
    out = array.array("h", [0]) * n_dst
    ratio = src_rate / dst_rate
    last = n_src - 1
    for i in range(n_dst):
        pos = i * ratio
        i0 = int(pos)
        if i0 >= last:
            out[i] = src[last]
            continue
        frac = pos - i0
        s0, s1 = src[i0], src[i0 + 1]
        out[i] = int(round(s0 + (s1 - s0) * frac))
    return out.tobytes()


def read_pcm_from_wav(path: Path) -> tuple[bytes, int]:
    """读 WAV，返回 (16k PCM bytes, 时长秒)。要求单声道 16bit，采样率不是 16k 时自动重采样。"""
    with wave.open(str(path), "rb") as wav:
        channels, width, rate, frames = wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()
        if channels != 1 or width != 2:
            raise SystemExit(f"{path} 需为单声道 16bit，当前 channels={channels} sampwidth={width}")
        pcm = wav.readframes(frames)
    if rate != TARGET_RATE:
        print(f"音频是 {rate}Hz，自动重采样到 {TARGET_RATE}Hz（线性插值）", flush=True)
        pcm = resample_pcm16(pcm, rate, TARGET_RATE)
    return pcm, len(pcm) / 2 / TARGET_RATE


def read_pcm_from_raw(path: Path) -> tuple[bytes, float]:
    pcm = path.read_bytes()
    return pcm, len(pcm) / 2 / TARGET_RATE


def event_id() -> str:
    return f"event_{uuid.uuid4().hex[:16]}"


class RealtimeAsrTester:
    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.url = f"{args.base_url}?model={args.model}"
        self.ws = None
        self.events: list[dict] = []
        self.session_created = False
        self.session_updated = False
        self.finished = False
        self.errors: list[dict] = []
        self.partials: list[tuple[float, str]] = []
        self.finals: list[tuple[float, str]] = []
        self.t0 = 0.0

    # ---------- 连接 ----------
    def connect(self) -> float:
        start = time.time()
        self.ws = websocket.create_connection(
            self.url,
            header=[
                f"Authorization: Bearer {self.args.api_key}",
                "OpenAI-Beta: realtime=v1",
            ],
            timeout=self.args.connect_timeout,
        )
        self.ws.settimeout(0.05)
        self.log(f"已连接 {self.url}（{time.time() - start:.2f}s）")
        return time.time() - start

    def send(self, payload: dict) -> None:
        self.ws.send(json.dumps(payload, ensure_ascii=False))

    # ---------- 事件泵 ----------
    def pump(self, wait: float = 0.0) -> None:
        """读走所有已到达的事件。wait>0 时最多等 wait 秒。"""
        deadline = time.time() + wait
        while True:
            try:
                raw = self.ws.recv()
            except websocket.WebSocketTimeoutException:
                if time.time() >= deadline:
                    return
                continue
            except websocket.WebSocketConnectionClosedException:
                self.log("服务端关闭了连接")
                self.finished = True
                return
            if not raw:
                continue
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                self.log(f"非 JSON 消息：{raw!r}")
                continue
            self.handle(data)
            if self.finished:
                return

    def handle(self, data: dict) -> None:
        self.events.append(data)
        mtype = str(data.get("type") or "")
        elapsed = time.time() - self.t0 if self.t0 else 0.0
        if self.args.verbose:
            self.log(f"<- {mtype} {json.dumps(data, ensure_ascii=False)[:400]}")
        if mtype == "session.created":
            self.session_created = True
        elif mtype == "session.updated":
            self.session_updated = True
        elif mtype == "conversation.item.input_audio_transcription.text":
            preview = f"{data.get('text') or ''}{data.get('stash') or ''}"
            if preview:
                self.partials.append((elapsed, preview))
                print(f"[{elapsed:6.2f}s] 中间  {preview}", flush=True)
        elif mtype == "conversation.item.input_audio_transcription.completed":
            transcript = str(data.get("transcript") or "")
            self.finals.append((elapsed, transcript))
            print(f"[{elapsed:6.2f}s] 最终  {transcript}", flush=True)
        elif mtype == "session.finished":
            self.finished = True
            self.log(f"<- session.finished（{elapsed:.2f}s）")
        elif mtype == "error":
            err = data.get("error") or data
            self.errors.append(err)
            print(f"[{elapsed:6.2f}s] 错误  {json.dumps(err, ensure_ascii=False)}", flush=True)
        else:
            # 未知事件也打出来，方便对照协议变化
            if not self.args.verbose:
                print(f"[{elapsed:6.2f}s] 事件  {mtype}", flush=True)

    # ---------- 协议动作 ----------
    def update_session(self) -> None:
        session: dict = {
            "modalities": ["text"],
            "input_audio_format": self.args.audio_format,
            "sample_rate": TARGET_RATE,
        }
        if self.args.language and self.args.language != "auto":
            session["language"] = self.args.language
        if self.args.no_vad:
            session["turn_detection"] = None
        else:
            detection = {"type": "server_vad", "silence_duration_ms": self.args.silence_ms}
            if self.args.vad_threshold is not None:
                detection["threshold"] = self.args.vad_threshold
            session["turn_detection"] = detection
        self.send({"event_id": event_id(), "type": "session.update", "session": session})
        deadline = time.time() + self.args.connect_timeout
        while not self.session_updated and time.time() < deadline and not self.finished:
            self.pump(wait=0.1)
        if not self.session_updated:
            self.log("警告：未等到 session.updated，继续发送音频")

    def append_audio(self, chunk: bytes) -> None:
        self.send({
            "event_id": event_id(),
            "type": "input_audio_buffer.append",
            "audio": base64.b64encode(chunk).decode("ascii"),
        })

    def commit(self) -> None:
        self.send({"event_id": event_id(), "type": "input_audio_buffer.commit"})

    def finish(self) -> None:
        self.send({"event_id": event_id(), "type": "session.finish"})

    # ---------- 音频流 ----------
    def stream_pcm(self, pcm: bytes, realtime: bool) -> None:
        chunk_bytes = max(320, int(TARGET_RATE * 2 * self.args.chunk_ms / 1000))
        total = (len(pcm) + chunk_bytes - 1) // chunk_bytes
        self.t0 = time.time()
        for index, start in enumerate(range(0, len(pcm), chunk_bytes)):
            self.append_audio(pcm[start:start + chunk_bytes])
            self.pump()
            if realtime:
                target = self.t0 + (index + 1) * self.args.chunk_ms / 1000
                delay = target - time.time()
                if delay > 0:
                    self.pump(wait=delay)
        self.log(f"音频发送完成：{total} 块 / {self.args.chunk_ms}ms（{'实时节奏' if realtime else '全速'}）")

    def wait_finished(self, timeout: float) -> None:
        deadline = time.time() + timeout
        while not self.finished and time.time() < deadline:
            self.pump(wait=0.2)

    # ---------- 工具 ----------
    def log(self, message: str) -> None:
        print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)

    def summary(self, duration: float) -> int:
        print("\n================ 结果 ================")
        print(f"模型       : {self.args.model}")
        print(f"音频       : {duration:.2f}s，{TARGET_RATE}Hz mono 16bit")
        print(f"事件总数   : {len(self.events)}  中间结果 {len(self.partials)} 条，最终结果 {len(self.finals)} 条，错误 {len(self.errors)} 个")
        first_partial = self.partials[0][0] if self.partials else None
        last_final = self.finals[-1][0] if self.finals else None
        print(f"首条中间结果: {f'{first_partial:.2f}s' if first_partial is not None else '无'}")
        print(f"末条最终结果: {f'{last_final:.2f}s' if last_final is not None else '无'}")
        text = "".join(t for _, t in self.finals).strip()
        print(f"识别文本   : {text or '（空）'}")
        if not self.finals:
            print("提示：没有拿到最终结果。先看上面的错误事件；用 -v 看完整协议往来。")
        ok = bool(self.finals) and not self.errors
        print(f"结论       : {'通过' if ok else '未通过'}")
        return 0 if ok else 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="qwen3-asr-flash-realtime 实时识别测试",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    src = parser.add_argument_group("音频输入（二选一）")
    src.add_argument("--audio", type=Path, help="WAV 文件（单声道 16bit；非 16kHz 自动重采样）")
    src.add_argument("--raw", type=Path, help="裸 PCM 文件（16kHz 单声道 16bit，无头）")
    src.add_argument("--mic", type=float, metavar="SECONDS", help="从麦克风录 N 秒（需 sounddevice + numpy）")

    conn = parser.add_argument_group("连接配置（默认取 config/config.yaml 的 asr 段）")
    conn.add_argument("--config", type=Path, default=None, help="默认自动向上找 config/config.yaml")
    conn.add_argument("--api-key", default=None, help="覆盖配置；也可用环境变量 DASHSCOPE_API_KEY")
    conn.add_argument("--model", default=None, help=f"默认 {DEFAULT_MODEL}")
    conn.add_argument("--base-url", default=None, help=f"默认 {DEFAULT_BASE_URL}")
    conn.add_argument("--language", default=None, help="auto/zh/en，默认取配置；auto 时不发送 language 字段")
    conn.add_argument("--connect-timeout", type=float, default=10.0)

    proto = parser.add_argument_group("协议参数")
    proto.add_argument("--audio-format", default="pcm", choices=["pcm"])
    proto.add_argument("--no-vad", action="store_true", help="关闭服务端 VAD，发完音频后手动 commit")
    proto.add_argument("--silence-ms", type=int, default=None, help="VAD 静音判定时长，默认取配置或 800")
    proto.add_argument("--vad-threshold", type=float, default=None, help="VAD 阈值，不填用服务端默认")
    proto.add_argument("--chunk-ms", type=int, default=100, help="每块音频时长（毫秒）")
    proto.add_argument("--fast", action="store_true", help="不按实时节奏发送，一次全速灌完")
    proto.add_argument("--finish-timeout", type=float, default=15.0, help="等待 session.finished 的超时")
    proto.add_argument("-v", "--verbose", action="store_true", help="打印全部原始事件")
    return parser.parse_args()


def record_mic(seconds: float) -> bytes:
    try:
        import numpy as np  # noqa: F401
        import sounddevice as sd
    except ImportError:
        raise SystemExit("麦克风模式需要：pip install sounddevice numpy") from None
    import sounddevice as sd

    print(f"开始录音 {seconds:.0f}s ...", flush=True)
    frames = int(TARGET_RATE * seconds)
    data = sd.rec(frames, samplerate=TARGET_RATE, channels=1, dtype="int16")
    sd.wait()
    print("录音结束", flush=True)
    return data.tobytes()


def main() -> int:
    args = parse_args()
    cfg = load_asr_config(args.config or find_default_config())

    args.api_key = args.api_key or os.getenv("DASHSCOPE_API_KEY") or cfg.get("api_key")
    args.model = args.model or cfg.get("model") or DEFAULT_MODEL
    args.base_url = args.base_url or cfg.get("base_url") or DEFAULT_BASE_URL
    args.language = args.language or cfg.get("language") or "auto"
    args.silence_ms = args.silence_ms or int(cfg.get("vad_silence_ms") or 800)
    if args.vad_threshold is None:
        args.vad_threshold = cfg.get("vad_threshold")

    if not args.api_key:
        print("缺少 api_key：用 --api-key、DASHSCOPE_API_KEY，或在 config/config.yaml 的 asr 段配置。", file=sys.stderr)
        return 2

    key = str(args.api_key)
    print(f"api_key: {key[:4]}…（长度 {len(key)}）  model: {args.model}", flush=True)

    # ---- 取音频 ----
    if args.mic:
        pcm, duration = record_mic(args.mic), args.mic
    elif args.audio:
        pcm, duration = read_pcm_from_wav(args.audio)
    elif args.raw:
        pcm, duration = read_pcm_from_raw(args.raw)
    else:
        print("请指定 --audio / --raw / --mic 之一。", file=sys.stderr)
        return 2
    if not pcm:
        print("音频为空。", file=sys.stderr)
        return 2

    tester = RealtimeAsrTester(args)
    try:
        tester.connect()
        tester.update_session()
        tester.stream_pcm(pcm, realtime=not args.fast)
        if args.no_vad:
            tester.commit()
            tester.pump(wait=0.3)
        tester.finish()
        tester.wait_finished(args.finish_timeout)
    except KeyboardInterrupt:
        print("\n已中断", file=sys.stderr)
        return 130
    except Exception as exc:  # noqa: BLE001 - 测试脚本要把原始异常完整打出来
        print(f"\n异常：{type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    finally:
        try:
            if tester.ws is not None:
                tester.ws.close()
        except Exception:  # noqa: BLE001
            pass

    if not tester.finished:
        print(f"\n等待 session.finished 超时（{args.finish_timeout}s）", file=sys.stderr)
    return tester.summary(duration)


if __name__ == "__main__":
    raise SystemExit(main())
