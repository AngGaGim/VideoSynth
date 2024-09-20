import logging

from flask_restful import Resource, reqparse,marshal
from core.errors.generator_error import GeneratorRequestError
from controllers.generate import api
from services.generate.match_service import MatchService
from schedule.generator_task import match_video_schedule_task,tts_schedule_task,generate_video_schedule_task
from datetime import datetime
from fields.generate.generate_fields import generate_fields

import uuid,os

def validate_content(text):
    if not text:
        raise GeneratorRequestError('text is empty')
    text=text.strip()
    return text



class GeneratorApi(Resource):
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('text', type=validate_content, nullable=False, required=True, location='form')
        parser.add_argument('lang', type=str, nullable=False, required=True, location='form')

        args = parser.parse_args()
        text =args['text']
        lang= args['lang']
        input_text_list = [item for item in text.split("。") if len(item) != 0]
        task_id=uuid.uuid4()
        param_db={
            'task_id':task_id,
            'number':0,
            "sub_text":"",
            "match_file":"",
            "created_at":datetime.now(),
            "updated_at": datetime.now(),
            "error":"",
            "status":"start",
        }
        try:
            # 初始化目录
            root_path = os.path.join(os.getcwd(), f'source/{task_id}')
            os.makedirs(os.path.join(os.getcwd(), "source/outputs"), exist_ok=True)
            os.makedirs(os.path.join(root_path, f'audio/{lang}'), exist_ok=True)
            os.makedirs(os.path.join(root_path, f"subtitles/{lang}"), exist_ok=True)
            os.makedirs(os.path.join(root_path, f"video/{lang}"), exist_ok=True)
            os.makedirs(os.path.join(root_path, f"output/{lang}"), exist_ok=True)

            task_id=str(task_id)
            num=len(input_text_list)
            match_video_schedule_task.delay(input_text_list,param_db)
            tts_schedule_task.delay(num,task_id,[],lang)
            # task_id=uuid.UUID("fa10f1d6-b090-4499-a4a7-91d984027cde")
            generate_video_schedule_task.delay(task_id,lang,num,[])

        except Exception as e:
            pass

        # 合成完视频返回视频路径
        return marshal({'task_id':task_id,'status': 'start successfully.'}, generate_fields)


api.add_resource(GeneratorApi, '/generator')

