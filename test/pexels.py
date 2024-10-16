
import os

# os.environ['http_proxy'] = 'http://13.236.185.47:51421'
# os.environ['https_proxy'] = 'http://13.236.185.47:51421'


DOWNLOADER_API_KEY="QtjpJD3b7wOAzmvwO6Weo6P1sgasWeykwsKOcLT53iTQIVZOlaJR95ya"
DOWNLOADER_API_URL="https://api.pexels.com/videos/search"

import requests
url=DOWNLOADER_API_URL
api_key=DOWNLOADER_API_KEY
params = {
    'query': 'pandas',
    'per_page': 10,
    "key": api_key,
    'page': 1,
    # 'orientation': 'landscape',
}
header = {'Authorization': api_key,'user-agent':"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"}
response = requests.get(url, params=params, headers=header)
print(response.status_code)


# -*- coding:utf-8 -*-
# @project: video_clip
# @filename: pexcels2.py
# @author: hongjiayin
# @time:  2024/08/21 17:06
# import requests
#
# # Pexels API Key
# API_KEY = 'CsF7tGc8A7JS2JQHhGIr1K2wwoQ1759iUJ6ueimGJcibFCEqVVnTx3nj'
# headers = {
#     'Authorization': API_KEY
# }
# API_URL='https://api.pexels.com/videos/search?query=nature&per_page=80&page=1'
# response = requests.get(API_URL, headers=headers)
# print(response.status_code)
# print(response.json())