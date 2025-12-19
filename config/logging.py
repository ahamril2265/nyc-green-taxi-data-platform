from loguru import logger
import sys

logger.remove()
logger.add(
    sys.stdout,
    level="INFO",
    format="{time} | {level} | {message}"
)

logger.add(
    "logs/pipeline.log",
    rotation="10 MB",
    level="INFO",
    format="{time} | {level} | {message}"
)
