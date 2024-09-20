import logging
import os

import app
from extensions.ext_database import db
from models.pipline.handler import HandlerModel
from services.pipline.handler_service import HandlerService
from services.storage.es_service import ESService
from core.utils.api_utils import cogvlm_api_call, qwen2_api_call, text_to_vector
from services.minio_service import MINIO

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


@app.celery.task(queue='handler_clip')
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


@app.celery.task(queue='handler_describe')
def describe_schedule_task():

    logger.info('describe_schedule_task started')
    # 获取数据库下状态为clipped的文件
    records = db.session.query(HandlerModel).filter_by(status='clipped').all()
    description_dict = {}
    for index,record in enumerate(records):
        clipped_file = record.path
        clipped_temp_file=MINIO.download_file('video', clipped_file)
        logger.info(f"clipped_file {clipped_file}")
        en_description = cogvlm_api_call(clipped_temp_file)
        zh_description = qwen2_api_call(en_description, "将英文翻译成中文")
        status = 'described'
        description_dict[clipped_file] = {'en_description': en_description, 'status': status,
                                          'zh_description': zh_description,
                                          'tag':record.tag}
        record.description = zh_description
        record.status = status
        logger.info('writing to es...')
        write_to_es(description_dict[clipped_file],clipped_file,index)
        logger.info(f"{clipped_file},{zh_description}")
        db.session.commit()
        os.remove(clipped_temp_file)

    logger.info("describe schedule task :成功写入handler记录")

    logger.info("describe schedule task finished")


def write_to_es(items:dict,path:str,index:int):
    # 写入es中
    es = ESService()
    # for key, value in description_dict.items():

    en_description = items['en_description']
    zh_description = items['zh_description']
    tag=items['tag']
    vector = text_to_vector(zh_description)
    es.write_data(index, {'en_description': en_description, 'vector_field': vector,
                          'path': path, 'zh_description': zh_description,'tag':tag})