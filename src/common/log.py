import os
import sys
import time
from pathlib import Path
sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))

# Force UTF-8 for stdout/stderr on Windows to avoid UnicodeEncodeError in logging
# Ensure Python IO uses UTF-8 encoding (affects stdout/stderr streams)
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

# Force UTF-8 encoding for stdout/stderr on Windows to avoid UnicodeEncodeErrors
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
        sys.stderr.reconfigure(encoding='utf-8', errors='backslashreplace')
    except AttributeError:
        pass

import logging
import logging.config as log_config
from .config import expand_runtime_path, g_config, get_runtime_root

_SILENT_CONSOLE = os.environ.get("CLI_SILENT_LOGS") == "1"


appendstr = ""

if os.name == "posix":
    cmd = "cat /proc/self/cgroup"
    output = os.popen(cmd)
    rests = output.readlines()
    if len(rests) == 0:
        container_message = ""
    else:
        container_message = rests[0]

    if container_message and "docker" in container_message:
        appendstr= container_message.strip().split("docker")[-1][1:]
    elif container_message and "kubepods" in container_message and "/" in container_message:
        appendstr= container_message.strip().split("/")[-1][:12]


class WinSafeTimedRotatingFileHandler(logging.handlers.TimedRotatingFileHandler):
    """
    Windows 安全的 TimedRotatingFileHandler。
    在 Windows 上，日志文件轮转（重命名）可能因文件被其他进程占用而抛出
    PermissionError [WinError 32]。本类捕获该错误，优雅跳过本次轮转并
    推进下次轮转时间，避免异常传播导致应用崩溃。
    """
    def doRollover(self):
        # 先关闭当前流，再尝试轮转
        if self.stream:
            self.stream.close()
            self.stream = None
        try:
            super().doRollover()
        except PermissionError:
            # Windows 上文件被其他进程锁定时跳过本次轮转，继续写入原文件
            if not self.delay:
                self.stream = self._open()
            # 推进轮转时间，避免每次写日志都重试轮转
            current_time = int(time.time())
            new_rollover_at = self.computeRollover(current_time)
            while new_rollover_at <= current_time:
                new_rollover_at += self.interval
            self.rolloverAt = new_rollover_at


class SafeConsoleStreamHandler(logging.StreamHandler):
    """Console handler that survives terminals with limited encodings."""

    def emit(self, record):
        try:
            super().emit(record)
        except UnicodeEncodeError:
            try:
                msg = self.format(record)
                stream = self.stream
                # Fall back to pure ASCII so even GBK-wrapped Windows terminals can print it.
                safe_msg = msg.encode("ascii", errors="backslashreplace").decode("ascii")
                stream.write(safe_msg + self.terminator)
                self.flush()
            except Exception:
                self.handleError(record)


_LOG_FORMATTER = logging.Formatter(
    "%(asctime)s.%(msecs)03d - %(filename)s[line:%(lineno)d] - %(levelname)7s: %(name)10s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

def config_logger(log_dir, log_level, name):
    """配置根 logger：带轮转的文件 handler + 控制台 handler。"""
    if not log_level:
        log_level = "INFO"

    log_dir = str(log_dir)
    filename = os.path.join(log_dir, f'{appendstr}_{name}.log')
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    log_level_num = getattr(logging, log_level.upper(), logging.INFO)

    # Windows 上使用自定义 handler 以避免轮转时的 PermissionError [WinError 32]
    if sys.platform == 'win32':
        file_handler = WinSafeTimedRotatingFileHandler(
            filename, when='d', interval=1, backupCount=10, encoding='utf-8'
        )
    else:
        file_handler = logging.handlers.TimedRotatingFileHandler(
            filename, when='d', interval=1, backupCount=10, encoding='utf-8'
        )
    file_handler.setFormatter(_LOG_FORMATTER)
    file_handler.setLevel(log_level_num)

    console_handler = SafeConsoleStreamHandler(stream=sys.stdout)
    console_handler.setFormatter(_LOG_FORMATTER)
    console_handler.setLevel(log_level_num)

    root_logger = logging.getLogger()
    root_logger.encoding = 'utf-8'
    root_logger.setLevel(log_level_num)
    # 清除已有 handler，避免重复配置时产生重复输出
    root_logger.handlers.clear()
    root_logger.addHandler(file_handler)
    if not _SILENT_CONSOLE:
        root_logger.addHandler(console_handler)

    return filename


logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("openai").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("websockets").setLevel(logging.WARNING)


# 创建日志存储路径
runtime_root = get_runtime_root()
LOG_PATH = Path(g_config["log"]["log_path"])
if not LOG_PATH.is_absolute():
    LOG_PATH = (runtime_root / LOG_PATH).resolve()
LOG_PATH.mkdir(parents=True, exist_ok=True)

def apply_runtime_log_config(config=None):
    global LOG_PATH, filename

    source_config = config if isinstance(config, dict) else g_config
    log_config = source_config.get("log", {}) if isinstance(source_config, dict) else {}
    log_path = expand_runtime_path(str(log_config.get("log_path") or LOG_PATH))
    if not log_path.is_absolute():
        log_path = (runtime_root / log_path).resolve()
    log_path.mkdir(parents=True, exist_ok=True)

    LOG_PATH = log_path
    filename = config_logger(LOG_PATH, log_config.get("log_level"), f"server")
    return filename


filename = apply_runtime_log_config(g_config)
logger = logging.getLogger()
