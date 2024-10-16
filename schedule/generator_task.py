import logging
from datetime import datetime
from sqlalchemy import desc
import app
from core.utils.api_utils import qwen2_api_call
from extensions.ext_database import db
from models.generator import GeneratorModel, RPAServerTaskStatus
from services.generate.generate_task_service import GenerateTaskService
from services.generate.match_service import MatchService
from services.generate.tts_service import TTSService
from services.minio_service import MINIO
from datetime import datetime

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

from sqlalchemy.orm.attributes import flag_modified


@app.celery.task(queue='generator_match')
def match_video_schedule_task(input_text_list: list, param_db: dict, task_id: str):
    logger.info("match video schedule task started.")
    MatchService.match(input_text_list, param_db)
    GenerateTaskService.update_task_status(task_id,RPAServerTaskStatus.MATCHED)
    logger.info("match video schedule task finished.")


@app.celery.task(queue='generator_tts')
def tts_schedule_task(num, task_id, recorded_num, lang):
    record = db.session.query(GeneratorModel).filter(
        GeneratorModel.task_id == task_id,
        GeneratorModel.status == "matched").order_by(
        desc(GeneratorModel.created_at)).first()
    run = True
    if record:
        sub_num = record.number
        if sub_num not in recorded_num:
            logger.info(f"record {sub_num} {record.sub_text}  {record.match_file}")
            recorded_num.append(sub_num)
            result = generate_tts.delay(record.sub_text, task_id, lang, sub_num)
            if result:
                record.status = 'tts'
                db.session.commit()
        if len(recorded_num) == num:
            run = False
    if run:
        tts_schedule_task.apply_async((num, task_id, recorded_num, lang), countdown=0.1)
    else:
        logger.info("tts schedule task finished.")
        GenerateTaskService.update_task_status(task_id,RPAServerTaskStatus.TTS)


@app.celery.task(queue='generator_tts')
def generate_tts(sub_text, task_id, lang, sub_num):
    logger.info("generate tts task started.")
    # 执行语音合成
    sub_text = qwen2_api_call(sub_text, "将中文句子翻译成较为简洁的英文") if lang == 'en' else sub_text
    TTSService.tts(text=sub_text, task_id=task_id, lang=lang, num=sub_num)
    logger.info("generate tts task finished.")
    return True


@app.celery.task(queue='generator_video')
def generate_video_schedule_task(task_id, lang, num, recorded_num):
    run = True
    logger.info("generate video task started.")
    # 获取数据库中tts记录
    record = db.session.query(GeneratorModel).filter(
        GeneratorModel.task_id == task_id,
        GeneratorModel.status == "tts"
    ).order_by(GeneratorModel.created_at).first()

    if record:
        logger.info(f"record {record.sub_text}  {record.match_file}")
        if record.number not in recorded_num:
            match_file = MINIO.download_file('video', record.match_file)
            logger.info(f"match_file {match_file}")
            GenerateTaskService.update_task_status(task_id, RPAServerTaskStatus.VIDEO)
            result = TTSService.video(task_id, record.number, lang, match_file)
            recorded_num.append(record.number)
            if result:
                record.status = 'generated'
                record.updated_at = datetime.now()
                db.session.commit()

    if len(recorded_num) == num:
        run = False
        GenerateTaskService.update_task_status(task_id,RPAServerTaskStatus.MERGE)
        url=TTSService.all_video(task_id, lang)
        GenerateTaskService.write_success_result(task_id,url)

    if run:
        generate_video_schedule_task.delay(task_id, lang, num, recorded_num)

    # if record.status == "tts":
    #     zh_matches = record.zh_matches
    #     en_matches = record.en_matches
    #     service = ComposeService()
    #     service.run(zh_matches, task_id, 'zh')
    #     service.run(en_matches, task_id, 'en')
    #
    #     logger.info("generate video schedule task :成功写入generator记录")

    logger.info("generate video task finished.")
