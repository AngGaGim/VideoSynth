import logging

import app
from services.pipline.downloader_service import DownloaderService

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


@app.celery.task(queue='crawl')
def crawl_schedule_task(param_db, keyword):
    logger.info('Crawling schedule task')

    # record = DownloaderModel(
    #     keyword=param_db.get('keyword'),
    #     created_at=param_db.get('created_at')
    # )

    # records=[record,record]
    # db.session.bulk_save_objects(records)
    # db.session.add(downloader)
    # db.session.commit()

    service = DownloaderService(keyword, param_db)
    service.run()

    logger.info("crawl schedule task finished")
