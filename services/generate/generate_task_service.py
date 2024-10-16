import logging
from typing import Any
from sqlalchemy.orm.attributes import flag_modified

from models.generator import GeneratorTask, RPAServerTaskStatus
from extensions.ext_database import db
from datetime import datetime


class GenerateTaskService:

    @staticmethod
    def create_task(inputs: dict, fragment: int = None, error: str = None) -> GeneratorTask:
        try:
            generator_task = GeneratorTask(
                inputs=inputs,
                fragment=fragment,
                error=error,
                task_status=RPAServerTaskStatus.START,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )

            db.session.add(generator_task)
            db.session.commit()
        except Exception as e:
            logging.exception(e.args)
        return generator_task

    @staticmethod
    def update_task_status(task_id: str, status: RPAServerTaskStatus):
        task = db.session.query(GeneratorTask).filter(
            GeneratorTask.id == task_id).first()
        task.updated_at = datetime.now()
        flag_modified(task, 'updated_at')

        task.task_status = status
        flag_modified(task, 'task_status')

        db.session.commit()
        logging.info(f"id: {task_id} 状态:{status} 成功更新generator_tasks记录")

    @staticmethod
    def write_success_result(task_id: str, url: str):
        task = db.session.query(GeneratorTask).filter(
            GeneratorTask.id == task_id).first()
        task.updated_at = datetime.now()
        task.task_status = RPAServerTaskStatus.FINISHED
        task.outputs = url
        flag_modified(task, 'task_status')
        flag_modified(task, 'updated_at')
        flag_modified(task, 'outputs')
        db.session.commit()

    @staticmethod
    def write_failed_result(arg: Any, task_id: str = None):
        if task_id:
            task = db.session.query(GeneratorTask).filter(
                GeneratorTask.id == task_id).first()
            task.error = arg.get('error', None)
            task.updated_at = datetime.now()
            task.task_status = RPAServerTaskStatus.CANCELLED
            flag_modified(task, 'task_status')
            flag_modified(task, 'updated_at')
        else:
            task = GeneratorTask(
                inputs=arg.get('inputs', None),
                fragment=arg.get('fragment', None),
                error=arg.get('error', None),
                task_status=RPAServerTaskStatus.CANCELLED,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            db.session.add(task)
        db.session.commit()
