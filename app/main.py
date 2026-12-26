import logging

from fastapi import FastAPI

from app.config import settings

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)
logger.info("Support Assistant started")

app = FastAPI(title="Support Assistant")

