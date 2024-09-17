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
from core.errors.pipline.downloader_error import DownloaderRequestError

video_download_url = os.getenv('DOWNLOADER_API_URL')
api_key = os.getenv('DOWNLOADER_API_KEY')
generate_keyword_url = os.getenv('GENERATE_KEYWORD_API_URL')
generate_keyword_api_key = os.getenv('GENERATE_KEYWORD_API_KEY')

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class DownloaderService:
    def __init__(self, downloader,keyword):
        self.keyword = keyword
        self.num = 0  # 下载数
        self.downloader = downloader
        self.start_time = time.time()

    @staticmethod
    def get_urls_keywords(keyword):
        keywords_list=DownloaderService.get_keyword_list(keyword)
        keyword_urls_dict = { keyword:DownloaderService.get_urls(keyword) for keyword in keywords_list }

        return keyword_urls_dict


    def run(self):
        keyword_list = self.get_keyword_list()
        self.downloader.related_keyword = ",".join(keyword_list)  # 更新衍生关键词
        self.downloader.source_url = video_download_url  # 更新视频源

        logger.info(keyword_list)
        for keyword in keyword_list:
            try:
                logger.info(f"Fetching URLs for keyword: {keyword}")
                urls = DownloaderService.get_urls(keyword)
                logger.info(f"Found {len(urls)} URLs for keyword '{keyword}'")
                self.download_videos(keyword,urls)
            except Exception as e:
                logger.info(f"e {e.args}")
                DownloaderService.handle_error(self.downloader,str(e))

        self.downloader.status='finished'
        DownloaderService.write_create_history(self.downloader)


    @staticmethod
    def get_urls(keyword):
        downloaded_videos_list = DownloaderService._get_downloaded_videos()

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
            cur_urls = [item['link'] for item in response_data['videos'][0]['video_files']
                        if item['link'].split('/')[5] not in downloaded_videos_list and
                        item['width']>720]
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
    def _get_downloaded_videos() -> list:
        project_root = Path(__file__).parents[2]
        download_path = os.path.join(project_root, f'data/unclipped')
        return list(set([file for r, _, files in os.walk(download_path) for file in files]))

    def download_videos(self, keyword,urls):

        current_file = Path(__file__)
        project_root = current_file.parents[2]
        download_path = os.path.join(project_root, f'data/unclipped/{keyword}')
        os.makedirs(download_path, exist_ok=True)

        for url in urls:
            try:
                video_name = f"{url.split('/')[5]}"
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
                self.downloader.video_numbers=self.num
            except Exception as e:
                self.downloader.status = 'error'
                self.downloader.error = str(e)
            finally:
                self.downloader.cost_time=time.time()-self.start_time
                DownloaderService.write_create_history(self.downloader)




    # def download_videos(self, keyword):
    #     current_file = Path(__file__)
    #     project_root = current_file.parents[2]
    #     download_path = os.path.join(project_root, f'data/unclipped/{keyword}')
    #     os.makedirs(download_path, exist_ok=True)
    #     urls = DownloaderService.get_urls(keyword)
    #
    #     logger.info(f"获取url：{len(urls)}条")
    #
    #     downloaded_videos_list = DownloaderService._get_downloaded_videos(download_path)
    #     for url in urls[:2]:
    #         video_name = f"{url.split('/')[5]}"
    #         if video_name in downloaded_videos_list:
    #             continue
    #         response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, stream=True)
    #         total_size = int(response.headers.get('content-length', 0))
    #         progress_bar = tqdm(total=total_size, unit='B', unit_scale=True)
    #
    #         with open(f"{download_path}/{video_name}", 'wb') as f:
    #             logging.info(f'正在下载{url}')
    #             for chunk in response.iter_content(chunk_size=1024):
    #                 if chunk:
    #                     f.write(chunk)
    #                     progress_bar.update(len(chunk))
    #             self.num += 1


    @staticmethod
    def handle_error(downloader: DownloaderModel, error_message: str) -> DownloaderRequestError:
        downloader.cost_time=time.time()-downloader.cost_time
        downloader.error = error_message
        downloader.status = 'error'
        DownloaderService.write_create_history(downloader)
        raise DownloaderRequestError(error_message)

    @staticmethod
    def write_create_history(downloader: DownloaderModel):
        downloader.updated_at=datetime.now()
        db.session.add(downloader)
        db.session.commit()
        logger.info(f"DownloaderService.write_create_history: 成功写入downloader记录")
        return downloader.id