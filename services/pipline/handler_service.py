import logging
import os
import random
from datetime import datetime
import ffmpeg
import tempfile
from io import BytesIO
from moviepy.video.io.VideoFileClip import VideoFileClip

from core.errors.pipline.handler_error import HandlerRequestError
from extensions.ext_database import db
from models.pipline.handler import HandlerModel
from services.minio_service import MINIO

video_download_url = os.getenv('DOWNLOADER_URL')
api_key = os.getenv('DOWNLOADER_API_KEY')
generate_keyword_url = os.getenv('GENERATE_KEYWORD_URL')
generate_keyword_api_key = os.getenv('GENERATE_KEYWORD_API_KEY')

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class HandlerService:
    def __init__(self, duration, mode):

        # self.param_db_list = []
        self.duration = duration
        self.mode = mode

    def run(self):
        self.batch_clip_videos()


    def get_videos(self,fnm):
        objects=MINIO.get_objects('video',fnm)
        unclipped_videos=[ obj.object_name for obj in objects]
        return unclipped_videos

    def batch_clip_videos(self):

        duration = self.duration
        mode = self.mode
        # 获取已剪辑的视频路径
        # clipped_path = os.path.join(os.getcwd(), f'data/clipped/{duration}s')
        # os.makedirs(clipped_path, exist_ok=True)
        # unclipped_path = os.path.join(os.getcwd(), 'data/unclipped')
        # clipped_video_list = [file for _, _, files in os.walk(clipped_path) for file in files]

        clipped_path=f'data/clipped/{duration}s'
        clipped_video_list=self.get_videos('data/clipped')
        clipped_video_list_tmp = list(set([v.split(".")[0].rsplit("_", 1)[0].split('/')[-1] for v in clipped_video_list]))
        unclipped_video_list=self.get_videos('data/unclipped')
        unclipped_video_list=[video for video in unclipped_video_list if video.split('/')[-1].split('.')[0] not in clipped_video_list_tmp]

        logger.info(f"The number of unclipped videos : {len(unclipped_video_list)}")
        # 获取未剪辑的视频
        # unclipped_video_list = [os.path.join(root, file).replace("\\", "/") for root, _, files in
        #                         os.walk(unclipped_path) for file in files
        #                         if file.split(".")[0] not in clipped_video_list_tmp]


        for video_path in unclipped_video_list:
            param_db = {"duration": self.duration, "mode": self.mode, "path": "", "description": "",
                        "created_at": datetime.now(), "error": "", "status": "start"}
            video_path = video_path.replace("\\", "/")
            output_name = video_path.split('/')[-1].split(".")[0]
            tag = video_path.split('/')[-2]

            if "part" in video_path:
                continue
            try:
                input_file = MINIO.download_file('video', video_path)
                video = VideoFileClip(input_file)

            except Exception as e:
                logger.info(f"{e.args}")
                continue

            try:
                if mode == 'random':
                    output_path = clipped_path + "/" + f'{output_name}_{1}.mp4'
                    # logger.info(f"output_path: {output_path}")
                    # logger.info(f"video.duration: {video.duration}")
                    # logger.info(f"duration: {duration}")

                    if video.duration < duration:
                        start_time = 0
                        segment = video.subclip(start_time, video.duration)
                    else:
                        start_time = random.uniform(0, video.duration - duration)
                        segment = video.subclip(start_time, start_time + duration)
                    with tempfile.NamedTemporaryFile(dir=MINIO.temp_file_path,suffix=".mp4", delete=False) as temp_file:
                        temp_file_path = temp_file.name
                        logger.info("output_file_path: {}".format(temp_file_path))
                    segment.write_videofile(temp_file_path)
                    if MINIO.upload_file('video',output_path,temp_file_path):
                        os.remove(temp_file_path)

                    param_db['status'] = 'clipped'
                    param_db['path'] = output_path
                    param_db['tag'] = tag


                elif mode == 'sequence':
                    num_segments = int(video.duration // duration)
                    for j in range(num_segments):
                        output_path = clipped_path + "/" + f'{output_name}_{j + 1}.mp4'
                        start_time = j * duration + 1
                        segment = video.subclip(start_time, duration * (j + 1))
                        with tempfile.NamedTemporaryFile(dir=MINIO.temp_file_path, suffix=".mp4",
                                                         delete=False) as temp_file:
                            temp_file_path = temp_file.name
                            logger.info("output_file_path: {}".format(temp_file_path))
                        segment.write_videofile(temp_file_path)
                        if MINIO.upload_file('video', output_path, temp_file_path):
                            os.remove(temp_file_path)

                        param_db['status'] = 'clipped'
                        param_db['path'] = output_path
                        param_db['tag'] = tag
                video.close()

            except Exception as e:
                logger.info(f"{e.args}")
                param_db['status'] = 'error'
                param_db['error'] = str(e.args)
                break
            finally:

                os.remove(input_file)
                HandlerService.write_create_history(param_db)

    @staticmethod
    def handle_error(param_db: dict, error_message: str) -> HandlerRequestError:
        param_db['error'] = str(error_message)
        HandlerService.write_create_history(param_db)
        raise HandlerRequestError(error_message)

    @staticmethod
    def write_create_history(param_db: dict):
        record = HandlerModel(
            duration=param_db.get('duration'),
            mode=param_db.get('mode'),
            path=param_db.get('path'),
            tag=param_db.get('tag',None),
            description=param_db.get('description'),
            created_at=param_db.get('created_at'),
            status=param_db.get('status'),
            error=param_db.get('error')
        )

        db.session.add(record)
        db.session.commit()
