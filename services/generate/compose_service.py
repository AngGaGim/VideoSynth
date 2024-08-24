import os
from moviepy.video.io.VideoFileClip import VideoFileClip,AudioFileClip
from moviepy.editor import  concatenate,concatenate_videoclips,concatenate_audioclips,CompositeAudioClip
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

class ComposeService:

    def __init__(self):
        pass

    @staticmethod
    def init_path(task_id):
        root_path = os.path.join(os.getcwd(), f'source/{task_id}')
        video_path = os.path.join(root_path, 'video')
        os.makedirs(video_path,exist_ok=True)
        return root_path


    def run(self,matches,task_id,lang):
        root_path = ComposeService.init_path(task_id)
        # 获取音频文件列表
        audio_list=[os.path.join(root, file)  for root,_,files in os.walk(os.path.join(root_path,f'audio/{lang}')) for file in files]
        # 获取视频文件列表
        video_list=[ values['path'] for values in matches.values()]
        # 获取字幕文件列表
        sbt_list=[ os.path.join(root, file) for root,_,files in os.walk(os.path.join(root_path,f'subtitles/{lang}')) for file in files]
        print(audio_list,video_list,sbt_list)
        logger.info(f"{audio_list}\n{video_list}\n{sbt_list}")
        # for audio,video,stb in zip(audio_list,video_list,sbt_list):
        #     self.video()
    def video(self,video_save_path):
        pass
    # 传入task id 读取taskid、视频路径、
