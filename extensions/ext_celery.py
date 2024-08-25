from datetime import timedelta

from celery import Celery, Task
from flask import Flask


def init_app(app: Flask) -> Celery:
    class FlaskTask(Task):
        def __call__(self, *args: object, **kwargs: object) -> object:
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app = Celery(
        app.name,
        task_cls=FlaskTask,
        broker=app.config["CELERY_BROKER_URL"],
        backend=app.config["CELERY_BACKEND"],
        task_ignore_result=True,
    )

    celery_app.conf.update(
        result_backend=app.config["CELERY_RESULT_BACKEND"],
        broker_connection_retry_on_startup=True,
    )

    celery_app.set_default()
    app.extensions["celery"] = celery_app

    imports = [
        'schedule.crawl_task',
        'schedule.generator_task',
        'schedule.handler_task'
    ]

    import time
    from datetime import datetime
    beat_schedule = {
        'crawl_task':{
            'task': 'schedule.crawl_task.crawl_schedule_task',
            'schedule': timedelta(minutes=20),
            'args':['warehouse']
        },
        # 'generator_task1': {
        #     'task': 'schedule.generator_task.match_video_schedule_task',
        #     'schedule': timedelta(seconds=1),
        #
        # },
        # 'generator_task2': {
        #     'task': 'schedule.generator_task.tts_schedule_task',
        #     'schedule': timedelta(seconds=1),
        # },
        # 'generator_task3': {
        #     'task': 'schedule.generator_task.generate_video_schedule_task',
        #     'schedule': timedelta(seconds=1),
        # },
        # 'handler_task1': {
        #     'task': 'schedule.handler_task.clipper_schedule_task',
        #     'schedule': timedelta(seconds=1),
        # },
        # 'handler_task2': {
        #     'task': 'schedule.handler_task.describe_schedule_task',
        #     'schedule': timedelta(seconds=1),
        # }
    }

    celery_app.conf.update(
        beat_schedule=beat_schedule,
        imports=imports
    )

    return celery_app
