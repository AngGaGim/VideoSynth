import logging
import os
import random
from datetime import datetime

from moviepy.video.io.VideoFileClip import VideoFileClip

from core.errors.pipline.handler_error import HandlerRequestError
from extensions.ext_database import db
from models.pipline.handler import HandlerModel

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

    def batch_clip_videos(self):

        duration = self.duration
        mode = self.mode
        # 获取已剪辑的视频路径
        clipped_path = os.path.join(os.getcwd(), f'data/clipped/{duration}s')
        os.makedirs(clipped_path, exist_ok=True)

        unclipped_path = os.path.join(os.getcwd(), 'data/unclipped')
        clipped_video_list = [file for _, _, files in os.walk(clipped_path) for file in files]
        clipped_video_list_tmp = list(set([v.split(".")[0].rsplit("_", 1)[0] for v in clipped_video_list]))
        # 获取未剪辑的视频
        unclipped_video_list = [os.path.join(root, file).replace("\\", "/") for root, _, files in
                                os.walk(unclipped_path) for file in files
                                if file.split(".")[0] not in clipped_video_list_tmp]

        logging.info(f"unclipped video numbers: {len(unclipped_video_list)}")

        for video_path in unclipped_video_list:
            param_db = {"duration": self.duration, "mode": self.mode, "path": "", "description": "",
                        "created_at": datetime.now(), "error": "", "status": "start"}

            if "part" in video_path:
                continue
            try:
                video = VideoFileClip(video_path)
            except Exception:
                continue
            video_path = video_path.replace("\\", "/")
            output_name = video_path.split('/')[-1].split(".")[0]
            tag = video_path.split('/')[-2]
            try:
                if mode == 'random':
                    output_path = clipped_path + "/" + f'{output_name}_{1}.mp4'
                    logger.info(f"output_path: {output_path}")
                    logger.info(f"video.duration: {video.duration}")
                    logger.info(f"duration: {duration}")

                    if video.duration < duration:
                        start_time = 0
                        segment = video.subclip(start_time, video.duration)
                    else:
                        start_time = random.uniform(0, video.duration - duration)
                        segment = video.subclip(start_time, start_time + duration)
                    segment.write_videofile(output_path)
                    param_db['status'] = 'clipped'
                    param_db['path'] = output_path
                    param_db['tag'] = tag


                elif mode == 'sequence':
                    num_segments = int(video.duration // duration)
                    for j in range(num_segments):
                        output_path = clipped_path + "/" + f'{output_name}_{j + 1}.mp4'
                        start_time = j * duration + 1
                        segment = video.subclip(start_time, duration * (j + 1))
                        segment.write_videofile(output_path)
                        param_db['status'] = 'clipped'
                        param_db['path'] = output_path
                        param_db['tag'] = tag

            except Exception as e:
                param_db['status'] = 'error'
                param_db['error'] = str(e.args)

            HandlerService.write_create_history(param_db)
            # self.param_db_list.append(param_db)

    @staticmethod
    def handle_error(param_db: dict, error_message: str) -> HandlerRequestError:
        param_db['error'] = str(error_message)
        HandlerService.write_create_history(param_db)
        raise HandlerRequestError(error_message)

    @staticmethod
    def write_create_history(param_db: dict):
        record = HandlerModel(
            duration=param_db['duration'],
            mode=param_db['mode'],
            path=param_db['path'],
            tag=param_db['tag'],
            description=param_db['description'],
            created_at=param_db['created_at'],
            status=param_db['status'],
            error=param_db['error']

        )

        db.session.add(record)
        db.session.commit()
