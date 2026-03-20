import json
import logging
import os
import time
from pathlib import Path
from typing import Any, Dict

class JSONLinesHandler(logging.Handler):
    def __init__(self, filepath: str):
        super().__init__()
        self.filepath = Path(filepath)
        # Handle Windows/Linux path differences
        if os.name == 'nt' and filepath.startswith('/'):
            # Convert /tmp/... to C:/tmp/... or similar, or just strip leading slash to make it relative to root drive
            self.filepath = Path(os.environ.get('TEMP', 'C:/tmp')) / filepath.lstrip('/')
            
        self.filepath.parent.mkdir(parents=True, exist_ok=True)

    def emit(self, record: logging.LogRecord):
        try:
            log_entry = self.format(record)
            with open(self.filepath, 'a', encoding='utf-8') as f:
                f.write(log_entry + '\n')
        except Exception:
            self.handleError(record)

class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_record = {
            "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(record.created)),
            "level": record.levelname,
            "name": record.name,
            "message": record.getMessage(),
        }
        if hasattr(record, 'extra_data'):
            log_record.update(record.extra_data) # type: ignore
        if record.exc_info:
            log_record['exception'] = self.formatException(record.exc_info)
        return json.dumps(log_record)

def setup_logger(config: Dict[str, Any]) -> logging.Logger:
    logger = logging.getLogger("openclaw")
    
    level_str = config.get("level", "info").upper()
    level = getattr(logging, level_str, logging.INFO)
    logger.setLevel(level)
    
    # Remove existing handlers to avoid duplicates
    if logger.hasHandlers():
        logger.handlers.clear()

    formatter = JSONFormatter()

    # File Handler
    log_file = config.get("file", "/tmp/openclaw/logs/session.jsonl")
    file_handler = JSONLinesHandler(log_file)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console Handler
    if config.get("console", True):
        console_handler = logging.StreamHandler()
        # For console, standard format might be better, but we stick to JSON if requested
        console_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
        logger.addHandler(console_handler)

    return logger

