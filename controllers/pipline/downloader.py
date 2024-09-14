import logging
import time
from datetime import datetime

from flask_restful import Resource, marshal, reqparse
from controllers.pipline import api
from core.errors.pipline.downloader_error import DownloaderRequestError
from fields.pipline.download_fields import download_fields
from services.pipline.downloader_service import DownloaderService
from schedule.crawl_task import crawl_schedule_task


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
        param_db={
            'keyword':keyword,
            "related_keyword":"",
            "source_url":"",
            "video_numbers":"",
            'status':"",
            "cost_time":"",
            "updated_at":"",
            "start_time":time.time(),
            "created_at":datetime.now(),
            "error":"",
         }
        try:
            crawl_schedule_task.delay(keyword)
        except DownloaderRequestError as e:
            param_db['error']=str(e.description)
            DownloaderService.write_create_history(param_db)
            raise DownloaderRequestError(str(e.description))
        except Exception as e:
            param_db['error']=str(e)
            DownloaderService.write_create_history(param_db)
            raise DownloaderRequestError(str(e))

        return marshal({'status': 'success'}, download_fields)

class DownloaderStopApi(Resource):
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('keyword', type=validate_keyword, nullable=False, required=True, location='json')
        args = parser.parse_args()
        keyword=args['keyword']

api.add_resource(DownloaderStartApi, '/downloader/start')
api.add_resource(DownloaderStopApi, '/downlo ader/stop')
