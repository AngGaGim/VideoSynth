import logging

import app
from services.pipline.downloader_service import DownloaderService

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


@app.celery.task(queue='crawl')
def crawl_schedule_task(keyword):
    logger.info('Crawling schedule task')
    service = DownloaderService(keyword)
    service.run()
    logger.info("crawl schedule task finished")
