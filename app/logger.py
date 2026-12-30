import logging
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(settings.app_name)
