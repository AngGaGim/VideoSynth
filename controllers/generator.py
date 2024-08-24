from flask_restful import Resource, reqparse
from core.errors.generator_error import GeneratorRequestError
from controllers import api
from services.generate.match_service import MatchService
from schedule.generator_task import match_video_schedule_task,tts_schedule_task,generate_video_schedule_task
from datetime import datetime

def validate_content(text):
    if not text:
        raise GeneratorRequestError('text is empty')
    text=text.strip()
    return text



class GeneratorApi(Resource):
    def get(self):
        parser = reqparse.RequestParser()
        parser.add_argument('text', type=validate_content, nullable=False, required=True, location='form')

        args = parser.parse_args()
        text=args['text']
        param_db={
            'zh_matches':"",
            'en_matches':"",
            "error":"",
            "status":'start',
            "create_at":datetime.now()
        }
        try:
            task_id=MatchService.write_create_history(param_db)
            input_text_list = [item for item in text.split("。") if item]
            match_video_schedule_task.delay(input_text_list,task_id)
            tts_schedule_task.delay(task_id)
            generate_video_schedule_task.delay(task_id)


            pass
        except Exception as e:
            pass

        # 合成完视频返回视频路径
        return {'status':'success'}


api.add_resource(GeneratorApi, '/generate')

