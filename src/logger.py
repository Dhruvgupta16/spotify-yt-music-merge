import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from collections import deque
from datetime import datetime

# Maximum recent logs to retain in memory for GUI display (up to 10,000 entries)
MAX_MEMORY_LOGS = 10000
_recent_logs = deque(maxlen=MAX_MEMORY_LOGS)


class MemoryLogHandler(logging.Handler):
    """Stores the latest log messages in an in-memory queue for the UI."""
    def emit(self, record):
        try:
            msg = self.format(record)
            _recent_logs.append({
                "time": datetime.fromtimestamp(record.created).strftime("%H:%M:%S"),
                "level": record.levelname,
                "module": record.module,
                "message": record.getMessage(),
                "formatted": msg
            })
        except Exception:
            self.handleError(record)


class SafeStreamHandler(logging.StreamHandler):
    """Stream handler that safely handles Unicode on Windows consoles without charmap crashes."""
    def emit(self, record):
        try:
            super().emit(record)
        except (UnicodeEncodeError, OSError):
            try:
                msg = self.format(record)
                safe_msg = msg.encode("ascii", "replace").decode("ascii")
                self.stream.write(safe_msg + self.terminator)
                self.flush()
            except Exception:
                pass
        except Exception:
            pass


def setup_logger(log_dir=None, log_level=logging.INFO):
    """
    Sets up a centralized logger that outputs to:
    1. Rotating log file in <log_dir>/app.log (UTF-8 encoded)
    2. Safe console stream
    3. In-memory buffer for GUI polling
    """
    if log_dir is None:
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        log_dir = os.path.join(base_dir, "logs")

    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "app.log")

    logger = logging.getLogger("spotify_yt_syncer")
    logger.setLevel(log_level)

    if not logger.handlers:
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [%(module)s:%(lineno)d]: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # File handler (5 MB per file, max 3 backups, UTF-8 encoded with fallback)
        file_handler = RotatingFileHandler(
            log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8", errors="replace"
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Console handler with safe encoding
        if sys.stdout:
            try:
                if hasattr(sys.stdout, "reconfigure"):
                    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
            console_handler = SafeStreamHandler(sys.stdout)
            console_handler.setLevel(log_level)
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        # Memory handler for UI
        mem_handler = MemoryLogHandler()
        mem_handler.setLevel(log_level)
        mem_handler.setFormatter(formatter)
        logger.addHandler(mem_handler)

    return logger


def get_logger():
    """Gets the existing logger or initializes it."""
    logger = logging.getLogger("spotify_yt_syncer")
    if not logger.handlers:
        return setup_logger()
    return logger


def get_recent_logs(limit: int = 10000):
    """Returns a list of recent formatted log entries."""
    logs = list(_recent_logs)
    if limit and len(logs) > limit:
        logs = logs[-limit:]
    return [item.get("formatted", str(item)) if isinstance(item, dict) else str(item) for item in logs]


def clear_logs():
    """Clears in-memory logs."""
    _recent_logs.clear()
