import threading
from datetime import datetime

from flask import jsonify
from flask_restful import Resource, reqparse
from schedule.handler_task import clipper_schedule_task,describe_schedule_task
from controllers.pipline import api
from core.errors.pipline.handler_error import HandlerRequestError
from services.pipline.handler_service import HandlerService



def validate_duration(duration):
    if not duration:
        raise HandlerRequestError('param duration is empty')
    if not isinstance(duration, int):
        raise HandlerRequestError('param duration is not int')
    return duration


class HandlerApi(Resource):
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('duration', type=validate_duration, nullable=False, required=True, location='json')
        parser.add_argument('mode', type=str, nullable=False, required=True, location='json')

        args = parser.parse_args()
        duration = args['duration']
        mode = args['mode']
        mode = "random" if len(mode) == 0 else mode
        param_db = {
            "duration": duration,
            "mode": mode if len(mode)!=0 else 'random',
            "path": "",
            "description":"",
            # "start_time": time.time(),
            "created_at": datetime.now(),
            "error": "",
            "status": "start"
        }
        try:
            # 剪辑
            clipper_schedule_task.delay(duration,mode)
            # 生成描述
            describe_schedule_task.delay()
        except HandlerRequestError as e:
            # HandlerService.write_create_history()
            raise HandlerRequestError(str(e.description))
        except Exception as e:
            raise HandlerRequestError(str(e))

        return jsonify({"status": "start success"})


api.add_resource(HandlerApi, '/video/handler')
