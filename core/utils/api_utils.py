import logging
import os
import uuid

import json
import requests

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


def qwen2_api_call(content, description):

    url = os.getenv('QWEN_API_URL')
    api_key = os.getenv('QWEN_API_KEY')
    logger.info("url: {}, api_key: {}".format(url, api_key))
    headers = {'Content-Type': 'application/json',
               'Authorization': f'Bearer {api_key}'}
    body = {
        'model': 'qwen-max',
        "input": {
            "messages": [
                {
                    "role": "system",
                    "content": description
                },
                {
                    "role": "user",
                    "content": content
                }
            ]
        },
        "parameters": {
            "result_format": "json"
        }
    }
    response = requests.post(url, headers=headers, json=body)
    print(response.status_code)
    return json.loads(response.content)['output']['text']


def cogvlm_api_call(file, question="Summarize this video in one sentence", temperature=0.2):
    api_url = os.getenv('COGVLM_API_URL')
    file={'video':open(file,'rb')}
    data={'question':question,'temperature':temperature}
    response=requests.post(api_url,files=file,data=data)
    if response.status_code==200:
        return response.json()["answer"]


def text_to_vector(text):
    url = os.getenv('TEXT_TO_VEC_URL')
    api_key = os.getenv('TEXT_TO_VEC_API_KEY')
    payload = json.dumps({
        "input": text,
        "model": "text-embedding-v1"
    })
    headers = {
        'Authorization': f'Bearer {api_key}',
        'User-Agent': 'Apifox/1.0.0 (https://apifox.com)',
        'Content-Type': 'application/json'
    }
    response = requests.request("POST", url, headers=headers, data=payload).text

    vector = json.loads(response)['data'][0]['embedding']
    return vector


def tts_api_call(text, lang):
    appid = os.getenv('TTS_APPID')
    access_token = os.getenv('TTS_TOKEN')

    cluster = "volcano_tts"
    voice = "other"
    voice_type = "BV503_streaming" if lang == 'en' else "BV005_streaming"
    style_name = "neutral"
    tts_header = {"Authorization": f"Bearer;{access_token}"}
    api_url = os.getenv('TTS_API_URL')

    tts_json = {
        "app": {
            "appid": appid,
            "token": "access_token",
            "cluster": cluster
        },
        "user": {
            "uid": "388808087185088"
        },
        "audio": {
            "voice": voice,
            "voice_type": voice_type,
            "style_name": style_name,
            "encoding": "mp3",
            "speed": 10,
            # "speed_ratio":1.0,
            "volume": 10,
            "pitch": 10
        },
        "request": {
            "reqid": str(uuid.uuid4()),
            "text": text,
            "text_type": "plain",
            "operation": "query",
            "with_frontend": 1,
            "frontend_type": "unitTson"
        }
    }

    resp = requests.post(api_url, json.dumps(tts_json), headers=tts_header)
    return resp

