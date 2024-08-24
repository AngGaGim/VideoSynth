import datetime
import logging
from datetime import datetime
from core.utils.api_utils import qwen2_api_call
import app
from extensions.ext_database import db
from models.pipline.generator import GeneratorModel
from services.generate.match_service import MatchService
from services.generate.tts_service import TTSService
from services.generate.compose_service import ComposeService
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


# 入参：一段描述，入参处理：分句列表
# task1 检索匹配视频源、task2生成音频文件、字幕文件，
# task3:监测到匹配结果，开始生成视频
@app.celery.task(queue='generate')
def match_video_schedule_task(input_text_list, task_id):

    zh_matches = MatchService.match(input_text_list,lang='zh')
    input_text_list=[qwen2_api_call(text, "将中文句子翻译成较为简洁的英文") for text in input_text_list]
    en_matches = MatchService.match(input_text_list,lang='en')
    record = db.session.query(GeneratorModel).filter_by(id=task_id).first()
    record.zh_matches = zh_matches
    record.en_matches = en_matches
    record.updated_at = datetime.now()
    record.status = 'matched'
    db.session.commit()
    logger.info("match video schedule task :成功写入generator记录")


@app.celery.task(queue='generate')
def tts_schedule_task(task_id):

    logger.info(f"task_id:{task_id}")
    record = db.session.query(GeneratorModel).filter_by(id=task_id).first()
    if record.status == "matched":
        zh_matches = record.zh_matches
        en_matches = record.en_matches
        logger.info(zh_matches)
        service = TTSService()
        service.run(matches=zh_matches, task_id=task_id, lang='zh')
        service.run(matches=en_matches, task_id=task_id, lang='en')
        record.updated_at = datetime.now()
        record.status = 'tts'
        db.session.commit()
        logger.info("tts schedule task :成功写入generator记录")


@app.celery.task(queue='generate')
def generate_video_schedule_task(task_id):
    record = db.session.query(GeneratorModel).filter_by(id=task_id).first()
    if record.status == "tts":
        zh_matches = record.zh_matches
        en_matches = record.en_matches
        service = ComposeService()
        service.run(zh_matches,task_id,'zh')
        service.run(en_matches, task_id, 'en')

        logger.info("generate video schedule task :成功写入generator记录")
