import logging
import time
import uuid
from datetime import datetime

from flask_restful import Resource, marshal, reqparse
from controllers.pipline import api
from core.errors.pipline.downloader_error import DownloaderRequestError
from fields.pipline.download_fields import download_fields
from services.pipline.downloader_service import DownloaderService
from schedule.crawl_task import crawl_schedule_task
from models.pipline.downloader import DownloaderModel

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def validate_keyword(keyword):
    if not keyword:
        raise DownloaderRequestError('keyword is empty')
    keyword=keyword.strip()
    if len(keyword)<1:
        raise DownloaderRequestError('keyword is empty')
    return keyword


class DownloaderStartApi(Resource):
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('keyword', type=validate_keyword, nullable=False, required=True, location='json')
        args = parser.parse_args()
        keyword=args['keyword']
        downloader=DownloaderModel(
            keyword=keyword,
            created_at=datetime.now(),
            cost_time=time.time()
        )

        try:
            downloader.status='start'
            id=DownloaderService.write_create_history(downloader)
            crawl_schedule_task.delay(id,keyword)
        except DownloaderRequestError as e:
            DownloaderService.handle_error(downloader, str(e.description))
        except Exception as e:
            DownloaderService.handle_error(downloader, str(e))
        return marshal({'task_id':id,'status': 'start successfully.'}, download_fields)



api.add_resource(DownloaderStartApi, '/downloader/start')
