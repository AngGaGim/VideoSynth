import logging
import os
import time
from datetime import datetime
from pathlib import Path

import requests
from openai import OpenAI
from tqdm import tqdm

from extensions.ext_database import db
from models.pipline.downloader import DownloaderModel

video_download_url = os.getenv('DOWNLOADER_API_URL')
api_key = os.getenv('DOWNLOADER_API_KEY')
generate_keyword_url = os.getenv('GENERATE_KEYWORD_API_URL')
generate_keyword_api_key = os.getenv('GENERATE_KEYWORD_API_KEY')

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class DownloaderService:
    def __init__(self, keyword):
        logger.info('Initializing DownloaderService')
        self.keyword = keyword
        self.param_db = {
            'keyword':keyword,
            "related_keyword":"",
            "source_url":"",
            "video_numbers":"",
            'status':"",
            "cost_time":"",
            "updated_at":"",
            "start_time":time.time(),
            "created_at":datetime.now(),
            "error":"",
        }
        self.num = 0  # 下载数

    def run(self):
        keyword_list = self.get_keyword_list()
        self.param_db['related_keyword'] = ",".join(keyword_list)  # 更新衍生关键词
        self.param_db['source_url'] = video_download_url  # 更新视频源
        self.param_db['status'] = 'start'  # 更新任务状态
        logger.info(keyword_list)
        for keyword in keyword_list[:2]:
            logger.info(f"正在爬取: {keyword}")
            self.download_videos(keyword)

        self.param_db['status'] = 'end'
        self.param_db['video_numbers'] = self.num

        DownloaderService.write_create_history(self.param_db)


    @staticmethod
    def get_urls(keyword):
        urls = []
        per_page = 80
        url = video_download_url
        header = {'Authorization': api_key,
                  'user-agent': "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"}

        page = 1
        while True:
            params = {
                'query': keyword,
                'per_page': per_page,
                "key": api_key,
                'page': page,
                # 'orientation': 'landscape',
            }
            response = requests.get(url, params=params, headers=header)
            response_data = response.json()
            cur_urls = [item['video_files'][0]['link'] for item in response_data['videos']]
            urls.extend(cur_urls)
            if len(response_data.get('videos', [])) < per_page:
                break
            page += 1
        urls = list(set(urls))
        return urls

    def get_keyword_list(self):
        client = OpenAI(
            api_key=os.getenv('GENERATE_KEYWORD_API_KEY'),
            base_url=os.getenv('GENERATE_KEYWORD_API_URL'),
        )
        completion = client.chat.completions.create(
            model="moonshot-v1-8k",
            messages=[
                {"role": "system",
                 "content": "请根据输入的关键词生成5个近义词，输出结果不显示序号，如'1.'"},
                {"role": "user", "content": self.keyword}
            ],
            temperature=0.3,
        )
        result = completion.choices[0].message.content.split(",")
        result = [i.strip() for i in result]

        return result

    @staticmethod
    def _get_downloaded_videos(download_path: str) -> list:
        return list(set([file for r, _, files in os.walk(download_path) for file in files]))

    def download_videos(self, keyword):
        current_file = Path(__file__)
        project_root = current_file.parents[2]
        download_path = os.path.join(project_root, f'data/unclipped/{keyword}')
        os.makedirs(download_path, exist_ok=True)
        urls = DownloaderService.get_urls(keyword)

        logger.info(f"获取url：{len(urls)}条")

        downloaded_videos_list = DownloaderService._get_downloaded_videos(download_path)
        for url in urls[:2]:
            video_name = f"{url.split('/')[5]}"
            if video_name in downloaded_videos_list:
                continue
            response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, stream=True)
            total_size = int(response.headers.get('content-length', 0))
            progress_bar = tqdm(total=total_size, unit='B', unit_scale=True)

            with open(f"{download_path}/{video_name}", 'wb') as f:
                logging.info(f'正在下载{url}')
                for chunk in response.iter_content(chunk_size=1024):
                    if chunk:
                        f.write(chunk)
                        progress_bar.update(len(chunk))
                self.num += 1

    @staticmethod
    def write_create_history(param_db: dict):
        downloader = DownloaderModel(
            keyword=param_db.get('keyword'),
            related_keyword=param_db.get('related_keyword'),
            source_url=param_db.get('source_url'),
            video_numbers=param_db.get('video_numbers'),
            status=param_db.get('status'),
            cost_time=round(time.time() - param_db.get('start_time'), 2),
            created_at=param_db.get('created_at'),
            error=param_db.get('error'),
            updated_at=datetime.now()
        )
        db.session.add(downloader)
        db.session.commit()
