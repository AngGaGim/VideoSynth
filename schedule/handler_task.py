import app
import logging
from extensions.ext_database import db
import datetime
from services.pipline.downloader_service import  DownloaderService

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


@app.celery.task(queue='crawl')
def handler_schedule_task(param_db):
    logger.info('handler_schedule_task started')

    service=DownloaderService("warehouse",param_db)
    service.run()

    logger.info("crawl schedule task finished")

