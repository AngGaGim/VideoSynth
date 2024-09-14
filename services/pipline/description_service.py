from core.utils.api_utils import cogvlm_api_call,qwen2_api_call

import logging

logger=logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class DescribeService:
    def __init__(self):
        pass

    def run(self, clipped_files):
        description_dict = {}
        for file in clipped_files:
            en_description = cogvlm_api_call(file)
            zh_description=qwen2_api_call(en_description,"将英文翻译成中文")
            description_dict[file] = {'en_description': en_description, 'status': 'described',
                                      'zh_description':zh_description}
            logger.info(f"{file},{zh_description}")
        return description_dict
