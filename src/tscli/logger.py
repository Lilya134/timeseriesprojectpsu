"""Настройка логирования (ЛР 11): консоль + файл data/app.log."""

import logging
import sys
from pathlib import Path

_FMT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def setup_logging(verbose: bool = False, log_file: str = "data/app.log") -> logging.Logger:
    """Настраивает логгер пакета: консоль + файл, режим "a" (без перезаписи)."""
    level = logging.DEBUG if verbose else logging.INFO
    root = logging.getLogger("tscli")
    root.setLevel(logging.DEBUG)  # обработчики сами фильтруют свои уровни
    root.handlers.clear()

    console = logging.StreamHandler(sys.stderr)
    console.setLevel(level)
    console.setFormatter(logging.Formatter(_FMT, datefmt="%Y-%m-%d %H:%M:%S"))
    root.addHandler(console)

    if log_file:
        path = Path(log_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(path, mode="a", encoding="utf-8")
        fh.setLevel(logging.DEBUG)  # в файл пишем всё, включая DEBUG
        fh.setFormatter(logging.Formatter(_FMT))
        root.addHandler(fh)

    return root
