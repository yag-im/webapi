import datetime
import json
import logging
import typing as t

LogFormat = t.Literal["json", "console"]

CONSOLE_FMT = "[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s"


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry: dict[str, t.Any] = {
            "timestamp": datetime.datetime.fromtimestamp(record.created, tz=datetime.UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            entry["exc_info"] = self.formatException(record.exc_info)
        if record.stack_info:
            entry["stack_info"] = self.formatStack(record.stack_info)
        return json.dumps(entry, default=str)


class ColorFormatter(logging.Formatter):
    RESET = "\033[0m"
    LEVEL_COLORS = {
        logging.DEBUG: "\033[36m",  # cyan
        logging.INFO: "\033[32m",  # green
        logging.WARNING: "\033[33m",  # yellow
        logging.ERROR: "\033[31m",  # red
        logging.CRITICAL: "\033[1;31m",  # bold red
    }

    def format(self, record: logging.LogRecord) -> str:
        color = self.LEVEL_COLORS.get(record.levelno, "")
        return f"{color}{super().format(record)}{self.RESET}"


def init(log_format: LogFormat = "json") -> None:
    # log setup
    # TODO: make log_level configurable
    log_level = logging.DEBUG

    handler = logging.StreamHandler()
    handler.setFormatter(ColorFormatter(CONSOLE_FMT) if log_format == "console" else JsonFormatter())

    jbs_logger = logging.getLogger("webapi")
    jbs_logger.handlers.clear()
    jbs_logger.addHandler(handler)
    jbs_logger.setLevel(log_level)
    jbs_logger.propagate = False

    root_log = logging.getLogger()
    root_log.handlers.clear()
    root_log.addHandler(handler)
    root_log.setLevel(log_level)
    root_log.propagate = False

    # talkative modules:
    logging.getLogger("httpcore").setLevel(logging.INFO)
    # logging.getLogger("sqlalchemy").setLevel(logging.DEBUG)
