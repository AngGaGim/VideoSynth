import logging

from flask_restful import Resource, reqparse, marshal
from core.errors.generator_error import GeneratorRequestError, GeneratorTaskQueryError
from controllers.generate import api
from services.generate.match_service import MatchService
from services.generate.generate_task_service import GenerateTaskService

from schedule.generator_task import match_video_schedule_task, tts_schedule_task, generate_video_schedule_task
from datetime import datetime
from fields.generate.generate_fields import generate_fields
from extensions.ext_database import db
from models.generator import GeneratorTask
import uuid, os


def validate_content(text):
    if not text:
        raise GeneratorRequestError('text is empty')
    text = text.strip()
    return text


def validate_task_id(task_id):
    if not task_id:
        raise GeneratorRequestError('task_id is empty')
    return task_id


class GeneratorApi(Resource):
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('text', type=validate_content, nullable=False, required=True, location='form')
        parser.add_argument('lang', type=str, nullable=False, required=True, location='form')

        args = parser.parse_args()
        text = args['text']
        lang = args['lang']

        input_text_list = [item for item in text.split("。") if len(item) != 0]

        try:

            # 创建任务
            inputs = {'text': text, 'lang': lang}
            fragment = len(input_text_list)
            task = GenerateTaskService.create_task(inputs=inputs, fragment=fragment)
            task_id = task.id
            # 初始化目录
            root_path = os.path.join(os.getcwd(), f'source/{task_id}')
            os.makedirs(os.path.join(os.getcwd(), "source/outputs"), exist_ok=True)
            os.makedirs(os.path.join(root_path, f'audio/{lang}'), exist_ok=True)
            os.makedirs(os.path.join(root_path, f"subtitles/{lang}"), exist_ok=True)
            os.makedirs(os.path.join(root_path, f"video/{lang}"), exist_ok=True)
            os.makedirs(os.path.join(root_path, f"output/{lang}"), exist_ok=True)

            param_db = {
                'task_id': task_id,
                'number': 0,
                "sub_text": "",
                "match_file": "",
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
                "error": "",
                "status": "start",
            }
            match_video_schedule_task.delay(input_text_list, param_db, task_id)
            tts_schedule_task.delay(fragment, task_id, [], lang)
            # task_id=uuid.UUID("fa10f1d6-b090-4499-a4a7-91d984027cde")
            generate_video_schedule_task.delay(task_id, lang, fragment, [])

        except Exception as e:
            GenerateTaskService.write_failed_result({'inputs': input_text_list, 'error': str(e), 'fragment': fragment})
            return GeneratorRequestError(str(e))
        # 合成完视频返回视频路径
        return marshal({'task_id': task_id, 'task_status': task.task_status}, generate_fields)


class GeneratorTaskQueryApi(Resource):
    def get(self):
        parser = reqparse.RequestParser()
        parser.add_argument('task_id', type=validate_task_id, nullable=False, required=True, location='args')

        args = parser.parse_args()

        task_id = args['task_id']

        task = db.session.query(GeneratorTask).filter(
            GeneratorTask.id == task_id).first()
        if task:
            # 如果状态为finished，返回url
            return {'task_id': task_id, 'task_status': task.task_status, 'outputs': task.outputs}

        raise GeneratorTaskQueryError(f'task id:{task_id} not found')


api.add_resource(GeneratorApi, '/text2video/create_task')
api.add_resource(GeneratorTaskQueryApi, '/text2video/query_task_status')
