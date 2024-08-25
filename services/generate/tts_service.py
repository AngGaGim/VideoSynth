import base64
import json
import logging
import os.path
import subprocess
import time

from moviepy.video.io.VideoFileClip import VideoFileClip, AudioFileClip
from moviepy.editor import  concatenate,concatenate_videoclips,concatenate_audioclips,CompositeAudioClip

from core.utils.api_utils import tts_api_call

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

query = {
    "query": {
        "script_score": {
            "query": {
                "bool": {
                    "must_not": {
                        "ids": {
                            "values": []
                        }
                    }
                }
            },
            "script": {
                "source": "cosineSimilarity(params.query_vector, 'vector_field') + 1.0",
                "params": {"query_vector": ""}
            }
        }
    },
    "size": 1,
    "sort": [
        {"_score": {"order": "desc"}}
    ]
}


class TTSService:
    def __init__(self):
        pass

    @staticmethod
    def tts(text, lang, task_id, num):
        root_path = os.path.join(os.getcwd(), f'source/{task_id}')
        audio_save_path = os.path.join(root_path, f'audio/{lang}/{num}.mp3')
        sbt_save_path = os.path.join(root_path, f'subtitles/{lang}/{num}.srt')

        durations = []
        captions = []
        resp = tts_api_call(text, lang)
        if "data" in resp.json():
            data = resp.json()["data"]
            if "addition" in resp.json():
                addition = resp.json()["addition"]
                frontend = json.loads(resp.json()["addition"]["frontend"])
                words = frontend["words"]
                duration = float(addition["duration"]) / 1000
                durations.append(duration)
                delay = 0
                captions += TTSService._split(words, delay, lang)
                file_to_save = open(audio_save_path, "wb")
                file_to_save.write(base64.b64decode(data))  # 保存音频
                TTSService.srt(sbt_save_path,captions)  # 保存字幕
            else:
                TTSService.tts(text, lang, task_id, num)
    @staticmethod
    def all_video(task_id, lang):
        output_file = os.path.join(os.getcwd(), f'source/outputs/{task_id}_{lang}.mp4')
        videos=[ os.path.join(root,file) for root, _, files in os.walk(os.path.join(os.getcwd(),f"source/{task_id}/output")) for file in files]
        logger.info(f" videos :{videos}")
        clips = [VideoFileClip(video) for video in videos]
        concatenated = concatenate_videoclips(clips)
        concatenated.write_videofile(output_file)


    @staticmethod
    def video(task_id,num,lang,video):

        root_path=os.path.join(os.getcwd(),f"source/{task_id}")
        audio=os.path.join(root_path, f'audio/{lang}/{num}.mp3')
        sbt = f"./source/{task_id}/subtitles/{lang}/{num}.srt"
        video_save_path = os.path.join(root_path, f'video/{lang}/{num}.mp4')
        output_save_path = os.path.join(root_path, f'output/{lang}/{num}.mp4')
        blanck_audio_clip = AudioFileClip(f'{os.path.join(os.getcwd(), "source/blank.mp3")}').subclip(0, 0.5)
        video = VideoFileClip(video)
        try:
            audio_clips = AudioFileClip(audio)
        except:
            time.sleep(1)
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
        TTSService.compose(video_save_path,sbt,output_save_path)
        return True

    @staticmethod
    def compose(video,sbt,output_save_path):
        ffmpeg_command = f"ffmpeg -y -i {video} -vf subtitles={sbt} {output_save_path}"
        subprocess.call(ffmpeg_command, shell=True)
    @staticmethod
    def srt(sbt_save_path,captions):
        with open(sbt_save_path, 'w', encoding='utf-8') as f:
            for i, caption in enumerate(captions, 1):
                start_time = TTSService._format(caption['start'])
                end_time = TTSService._format(caption['end'])
                f.write(f"{i}\n")
                f.write(f"{start_time} --> {end_time}\n")
                f.write(f"{caption['text']}\n")
                f.write("\n")

    @staticmethod
    def _format(time):
        # 将时间转换为标准的srt时间格式
        milliseconds = int(float(time) * 1000)
        hours = milliseconds // (60 * 60 * 1000)
        milliseconds -= hours * (60 * 60 * 1000)
        minutes = milliseconds // (60 * 1000)
        milliseconds -= minutes * (60 * 1000)
        seconds = milliseconds // 1000
        milliseconds -= seconds * 1000
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"

    @staticmethod
    def _split(data, delay, lang):
        texts = []
        current_text = {'text': '', 'start': '', 'end': ''}
        for item in data:
            word = item['word'] + " " if lang != 'zh' else item['word']
            start_time = item['start_time']
            end_time = item['end_time']
            unit_type = item['unit_type']

            # 当unit_type为'mark'时，表示遇到了标点符号，将当前句子添加到句子列表中，并开始新的句子
            if unit_type == 'mark':
                if current_text['text']:
                    texts.append(current_text)
                    current_text = {'text': '', 'start': '', 'end': ''}
            else:
                # 将单词添加到当前句子中
                current_text['text'] += word

                # 更新当前句子的时间范围
                if not current_text['start']:
                    current_text['start'] = str(float(start_time) + delay)
                current_text['end'] = str(float(end_time) + delay)

        # 添加最后一个句子到句子列表中
        if current_text['text']:
            texts.append(current_text)
        return texts

    # @staticmethod
    # def write_create_history(param_db: dict):
    #     generator = GeneratorModel(
    #         zh_matches=param_db.get('zh_matches'),
    #         en_matches=param_db.get('en_matches'),
    #         error=param_db.get('error'),
    #         status=param_db.get('status'),
    #         created_at=param_db.get('create_at'),
    #         updated_at=datetime.now()
    #     )
    #     db.session.add(generator)
    #     db.session.commit()
    #
    #     return generator.id
