import logging

from src.common.log import filename, logger


def test_server_log_has_single_file_handler_for_active_log_file() -> None:
    active_log_path = str(filename)
    file_handlers = [
        handler
        for handler in logger.handlers
        if isinstance(handler, logging.FileHandler)
        and str(getattr(handler, "baseFilename", "")) == active_log_path
    ]

    assert len(file_handlers) == 1
