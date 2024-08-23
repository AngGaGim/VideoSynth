import app
import logging
from extensions.ext_database import db
import datetime
from services.pipline.downloader_service import  DownloaderService
from models.pipline.downloader import DownloaderModel
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


@app.celery.task(queue='crawl')
def crawl_schedule_task(param_db):
    logger.info('Crawling schedule task')
    # logger.info(param_db)

    # record = DownloaderModel(
    #     keyword=param_db.get('keyword'),
    #     created_at=param_db.get('created_at')
    # )

    # records=[record,record]
    # db.session.bulk_save_objects(records)
    # db.session.add(downloader)
    # db.session.commit()

    service=DownloaderService("warehouse",param_db)
    service.run()

    logger.info("crawl schedule task finished")

