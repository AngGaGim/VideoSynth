import os
import random
import time
from datetime import datetime

from moviepy.video.io.VideoFileClip import VideoFileClip

from flask import current_app as app
from extensions.ext_database import db
from models.pipline.handler import HandlerModel


class HandlerService:

    def __init__(self,duration,mode,param_db):
        self.duration = duration
        self.mode = mode
        self.param_db = param_db
        self.param_db_list = []


    def run(self):

        self.batch_clip_videos()
        HandlerService.write_create_history(param_db = self.param_db)

    def batch_clip_videos(self):

        duration=self.duration
        mode=self.mode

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
        print("unclipped video numbers:", len(unclipped_video_list))

        if len(mode) == 0:
            mode = "random"

        for video_path in unclipped_video_list[:1]:

            _start_time = time.time()
            # self.param_db['created_at'] = datetime.now()

            if "part" in video_path:
                continue
            video = VideoFileClip(video_path)
            output_name = video_path.replace("\\", "/").split('/')[-1].split(".")[0]
            output_path = clipped_path + "/" + f'{output_name}_{1}.mp4'
            if mode == 'random':
                if video.duration < duration:
                    start_time = 0
                    segment = video.subclip(start_time, video.duration)
                else:
                    start_time = random.uniform(0, video.duration - duration)
                    segment = video.subclip(start_time, start_time + duration)
                segment.write_videofile(output_path)

                # self.param_db['path'] = output_path
                # self.param_db['updated_at'] = datetime.now()
                # self.param_db['status'] = 'success'
                # self.param_db['clip_cost_time'] = time.time() - _start_time

            elif mode == 'sequence':
                num_segments = int(video.duration // duration)
                for j in range(num_segments):
                    start_time = j * duration + 1
                    segment = video.subclip(start_time, duration * (j + 1))
                    segment.write_videofile(output_path)

                    # self.param_db['path'] = output_path
                    # self.param_db['updated_at'] = datetime.now()
                    # self.param_db['status'] = 'success'
                    # self.param_db['clip_cost_time'] = time.time() - _start_time

    @staticmethod
    def write_create_history(param_db: dict):
        # records=[]
        # for param_db in param_db_list:
        #     record=HandlerModel(
        #         duration=param_db['duration'],
        #         mode=param_db['mode'],
        #         path=param_db['path'],
        #         # clip_cost_time=param_db['clip_cost_time'],
        #         # created_at=param_db['created_at'],
        #         # updated_at=param_db['updated_at'],
        #         # status=param_db['status'],
        #         # error=param_db['error']
        #     )
        #     records.append(record)
        # db.session.bulk_save_objects(records)
        # records = [HandlerModel(
        #     duration=param_db.get('duration'),
        #     mode=param_db.get('mode'),
        #     path=param_db.get('path')
        # ),
        #     HandlerModel(
        #         duration=param_db.get('duration'),
        #         mode=param_db.get('mode'),
        #         path=param_db.get('path')
        #     )
        #
        # ]

        # db.session.bulk_save_objects(records)
        db.session.add(
            HandlerModel(
                duration=param_db.get('duration'),
                mode=param_db.get('mode'),
                path=param_db.get('path')
            )

        )
        db.session.commit()
