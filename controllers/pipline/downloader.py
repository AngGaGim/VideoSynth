from flask_restful import Resource, marshal, reqparse
from controllers.pipline import api
from core.errors.pipline.downloader_error import DownloaderRequestError
from fields.pipline.download_fields import download_fields
from services.pipline.downloader_service import DownloaderService
from datetime import datetime
from schedule.crawl_task import crawl_schedule_task

def validate_keyword(keyword):
    if not keyword:
        raise DownloaderRequestError('keyword is empty')
    keyword=keyword.strip()
    if len(keyword)<1:
        raise DownloaderRequestError('keyword is empty')
    return keyword


class DownloaderApi(Resource):
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('keyword', type=validate_keyword, nullable=False, required=True, location='json')
        args = parser.parse_args()
        keyword=args['keyword']
        param_db={
            'keyword':keyword,
            'status':"",
            "created_at":datetime.now(),
            "error":""
        }
        try:
            crawl_schedule_task.delay(param_db)
        except DownloaderRequestError as e:
            raise DownloaderRequestError(str(e.description))
        except Exception as e:
            raise DownloaderRequestError(str(e))

        return marshal({'status': 'success'}, download_fields)

api.add_resource(DownloaderApi, '/video/downloader')
