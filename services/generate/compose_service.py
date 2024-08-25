import logging
import os
import subprocess

from moviepy.editor import concatenate_audioclips
from moviepy.video.io.VideoFileClip import VideoFileClip, AudioFileClip
from moviepy.editor import  concatenate,concatenate_videoclips,concatenate_audioclips,CompositeAudioClip

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class ComposeService:

    def __init__(self):
        pass

    @staticmethod
    def init_path(task_id):
        root_path = os.path.join(os.getcwd(), f'source/{task_id}')
        os.makedirs(root_path, exist_ok=True)
        os.makedirs(os.path.join(root_path,"video/zh"), exist_ok=True)
        os.makedirs(os.path.join(root_path,"video/en"), exist_ok=True)
        os.makedirs(os.path.join(root_path, "output/zh"), exist_ok=True)
        os.makedirs(os.path.join(root_path, "output/en"), exist_ok=True)
        os.makedirs(os.path.join(os.getcwd(), "source/outputs"), exist_ok=True)
        return root_path

    def run(self, matches, task_id, lang):
        root_path = ComposeService.init_path(task_id)
        # 获取音频文件列表
        audio_list = [os.path.join(root, file) for root, _, files in os.walk(os.path.join(root_path, f'audio/{lang}'))
                      for file in files]
        # 获取视频文件列表
        video_list = [values['path'] for values in matches.values()]
        # 获取字幕文件列表
        sbt_list = [os.path.join(root, file) for root, _, files in os.walk(os.path.join(root_path, f'subtitles/{lang}'))
                    for file in files]
        print(audio_list, video_list, sbt_list)
        logger.info(f"{audio_list}\n{video_list}\n{sbt_list}")
        idx=1
        self.videos=[]
        for audio, video, sbt in zip(audio_list, video_list, sbt_list):
            video_save_path=os.path.join(root_path, f'video/{lang}/{idx}.mp4')
            output_save_path=os.path.join(root_path,f'output/{lang}/{idx}.mp4')
            self.video(video, audio,video_save_path)
            sbt=f"./source/{task_id}/subtitles/{lang}/"+sbt.replace("\\", "/").split('/')[-1]
            logger.info(f"sbt: {sbt}")
            ComposeService.compose(video_save_path,sbt,output_save_path)
            idx+=1
            self.videos.append(output_save_path)

        if len(self.videos)>1:
            self.all_video(task_id,lang)


    def all_video(self,task_id,lang):
        output_file=os.path.join(os.getcwd(), f'source/outputs/{task_id}_{lang}.mp4')
        clips = [VideoFileClip(video) for video in self.videos]
        concatenated = concatenate_videoclips(clips)
        concatenated.write_videofile(output_file)

    def video(self, video, audio, video_save_path):
        video = VideoFileClip(video)
        logger.info(f"video_save_path:{video_save_path}")
        blanck_audio_clip = AudioFileClip(f'{os.path.join(os.getcwd(), "source/blank.mp3")}').subclip(0, 0.5)

        audio_clips = AudioFileClip(audio)
        audios = [blanck_audio_clip, audio_clips, blanck_audio_clip]
        audio = concatenate_audioclips(audios)
        video_duration = video.duration
        audio_duration = audio.duration

        if video_duration != audio_duration:
            rate = round((video_duration / audio_duration), 2)
            newvideo = video.fl_time(lambda t: rate * t, apply_to=['mask', 'audio'])
            newvideo = newvideo.set_duration(video.duration / rate)
            video_clip = newvideo.set_audio(audio)
        else:
            video_clip = video.set_audio(audio)
        new_video_clip = video_clip.resize(newsize=(1280, 720))
        new_video_clip.write_videofile(f'{video_save_path}', codec='libx264', audio_codec='aac')

    @staticmethod
    def compose(video,sbt,output_save_path):
        ffmpeg_command = f"ffmpeg -y -i {video} -vf subtitles={sbt} {output_save_path}"
        subprocess.call(ffmpeg_command, shell=True)

