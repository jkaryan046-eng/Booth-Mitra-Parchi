import logging
import sys
from pathlib import Path


def configure_logging(directory=None):
    directory = Path(directory or Path.home() / "BoothMitraParchi")
    directory.mkdir(parents=True, exist_ok=True)
    log_path = directory / "booth-mitra.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    logger = logging.getLogger("BoothMitraParchi")
    sys.excepthook = lambda kind, value, traceback: (
        logger.exception("Unhandled exception", exc_info=(kind, value, traceback))
    )
    return log_path
