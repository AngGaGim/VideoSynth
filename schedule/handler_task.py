import logging

import app
from extensions.ext_database import db
from models.pipline.handler import HandlerModel
from services.pipline.handler_service import HandlerService

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


@app.celery.task(queue='handler')
def clipper_schedule_task(duration,mode):
    logger.info('handler_schedule_task started')

    service = HandlerService(duration,mode)
    service.run()
    # param_db_list=service.param_db_list
    # records = []
    # for param_db in param_db_list:
    #     record = HandlerModel(
    #         duration=param_db['duration'],
    #         mode=param_db['mode'],
    #         path=param_db['path'],
    #         description=param_db['description'],
    #         # clip_cost_time=param_db['clip_cost_time'],
    #         created_at=param_db['created_at'],
    #         # updated_at=param_db['updated_at'],
    #         status=param_db['status'],
    #         error=param_db['error']
    #
    #     )
    #     records.append(record)
    # db.session.bulk_save_objects(records)
    # db.session.commit()
    logger.info("clipper schedule task finished")


@app.celery.task(queue='handler')
def describe_schedule_task():
    from services.storage.es_service import ESService
    from core.utils.api_utils import cogvlm_api_call, qwen2_api_call, text_to_vector
    logger.info('describe_schedule_task started')

    # 获取数据库下状态为clipped的文件
    records = db.session.query(HandlerModel).filter_by(status='clipped').all()
    description_dict = {}
    for record in records:
        clipped_file = record.path
        clipped_file=clipped_file.replace("video_clip","vid-synth")
        en_description = cogvlm_api_call(clipped_file)
        zh_description = qwen2_api_call(en_description, "将英文翻译成中文")
        status = 'described'
        description_dict[clipped_file] = {'en_description': en_description, 'status': status,
                                          'zh_description': zh_description}
        record.description = zh_description
        record.status = status
        logger.info(f"{clipped_file},{zh_description}")
        db.session.commit()

    logger.info("describe schedule task :成功写入handler记录")

    # 写入es中
    es = ESService()
    index = 0
    for key, value in description_dict.items():
        en_description = value['en_description']
        zh_description = value['zh_description']
        vector = text_to_vector(zh_description)
        es.write_data(index, {'en_description': en_description, 'vector_field': vector,
                              'path': key, 'zh_description': zh_description})
        index += 1

    logger.info("describe schedule task finished")
