import logging
import os


_NOISY_LOGGERS = (
    "",
    "httpx",
    "httpcore",
    "urllib3",
    "openai",
    "websockets",
    "asyncio",
    "faiss",
)


def configure_cli_logging() -> None:
    os.environ.setdefault("CLI_SILENT_LOGS", "1")
    os.environ.setdefault("LITELLM_LOG", "ERROR")

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(logging.NullHandler())
    root_logger.setLevel(logging.CRITICAL)

    for logger_name in _NOISY_LOGGERS:
        logger = logging.getLogger(logger_name)
        logger.handlers.clear()
        logger.propagate = False
        logger.setLevel(logging.CRITICAL)


configure_cli_logging()
