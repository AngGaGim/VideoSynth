import base64
import json
import logging
import os.path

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
    def init_path(task_id):
        root_path = os.path.join(os.getcwd(), f'source/{task_id}')
        audio_zh_path = os.path.join(root_path, 'audio/zh')
        subtitles_zh_path = os.path.join(root_path, 'subtitles/zh')

        audio_en_path = os.path.join(root_path, 'audio/en')
        subtitles_en_path = os.path.join(root_path, 'subtitles/en')
        path_list = [root_path, audio_zh_path, subtitles_zh_path, audio_en_path, subtitles_en_path]
        for path in path_list:
            os.makedirs(path, exist_ok=True)

        return root_path

    def run(self, matches: dict, task_id: str,lang:str) -> None:

        root_path = TTSService.init_path(task_id)

        for key, value in matches.items():
            self.durations = []
            self.captions = []
            text = value['description']
            audio_save_path = os.path.join(root_path, f'audio/{lang}/{key}.mp3')
            sbt_save_path = os.path.join(root_path, f'subtitles/{lang}/{key}.srt')
            try:
                self.tts(text,lang, audio_save_path, sbt_save_path)
            except Exception as e:
                logger.info(e.args)
    def tts(self, text, lang, audio_save_path, sbt_save_path):
        resp = tts_api_call(text, lang)
        if "data" in resp.json():
            data = resp.json()["data"]
            if "addition" in resp.json():
                addition = resp.json()["addition"]
                frontend = json.loads(resp.json()["addition"]["frontend"])
                words = frontend["words"]
                duration = float(addition["duration"]) / 1000

                self.durations.append(duration)
                delay = 0
                # if index > 0:
                #     delay = sum(self.durations[:index]) + index * 2 + 1

                self.captions += self.split(words, delay,lang)
                file_to_save = open(audio_save_path, "wb")
                file_to_save.write(base64.b64decode(data))
                self.srt(sbt_save_path)
            else:
                self.tts(text,lang, audio_save_path,sbt_save_path)

    def srt(self,sbt_save_path):
        with open(sbt_save_path, 'w', encoding='utf-8') as f:
            for i, caption in enumerate(self.captions, 1):
                start_time = self.format(caption['start'])
                end_time = self.format(caption['end'])
                f.write(f"{i}\n")
                f.write(f"{start_time} --> {end_time}\n")
                f.write(f"{caption['text']}\n")
                f.write("\n")

    def format(self,time):
        # 将时间转换为标准的srt时间格式
        milliseconds = int(float(time) * 1000)
        hours = milliseconds // (60 * 60 * 1000)
        milliseconds -= hours * (60 * 60 * 1000)
        minutes = milliseconds // (60 * 1000)
        milliseconds -= minutes * (60 * 1000)
        seconds = milliseconds // 1000
        milliseconds -= seconds * 1000
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"

    def split(self, data, delay, lang):
        texts = []
        current_text = {'text': '', 'start': '', 'end': ''}
        for item in data:
            word = item['word'] + " " if lang != 'zh' else ""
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
