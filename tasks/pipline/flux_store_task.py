import logging

from celery import shared_task

from extensions.ext_database import db
from models.pipline.flux import Flux
from core.tools.utils.file_utils import download_and_convert_to_filestorage
from services.minio_service import MINIO
from datetime import datetime

logger = logging.getLogger(__name__)


@shared_task(queue='flux')
def store_flux_task_queue(api_token: str, flux_id: str):
    """
    异步保存Flux任务到队列
    Usage: store_flux_task_queue.delay(flux_id)
    """

    flux = db.session.query(Flux).filter(Flux.id == flux_id).first()
    if not flux:
        raise Exception('Flux记录不存在')

    image_url = flux.result
    # 判断image_url是有效的url
    if not image_url or not image_url.startswith('http'):
        raise Exception('Flux记录无效')

    image_file = download_and_convert_to_filestorage(image_url)

    bucket = 'pipline'
    file_name = image_file.filename
    binary = image_file.read()
    path = f"flux/{api_token}/{flux_id}/{file_name}"

    try:
        MINIO.put(bucket, path, binary)
    except Exception as e:
        raise ValueError('文件上传失败')

    url = MINIO.get_public_url(bucket, path)

    flux.oss_bucket = bucket
    flux.oss_path = path
    flux.updated_at = datetime.now()
    db.session.commit()

    logger.info(f"图片的url为: {url}")
