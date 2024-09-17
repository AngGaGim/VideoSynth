import logging
import os
import time
from pathlib import Path

import app
from extensions.ext_database import db
from models.pipline.downloader import DownloaderModel
from services.pipline.downloader_service import DownloaderService

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


@app.celery.task(queue='crawl')
def crawl_schedule_task(id, keyword):
    logger.info('Crawling schedule task')
    downloader = db.session.query(DownloaderModel).filter(DownloaderModel.id == id).first()
    service = DownloaderService(downloader,keyword)
    service.run()


    logger.info("crawl schedule task finished")
