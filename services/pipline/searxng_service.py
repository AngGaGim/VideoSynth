import logging
import time
from extensions.ext_database import db
from core.errors.pipline.searxng_error import SearxngRequestError
from models.pipline.searxng import Searchxng
import requests
from datetime import datetime
import os

logger = logging.getLogger(__name__)

SEARCH_API_URL = os.environ.get('SEARCH_API_URL')


class SearchxngService:
    @staticmethod
    def search(query: str,param_db: dict) -> dict:
        url = f"{SEARCH_API_URL}/search"
        SearchxngService.write_create_history(param_db)
        try:
            payload = {
                'q': query,
                'format': 'json',
            }
            response = requests.post(url, data=payload)
            if response.status_code == 200:
                res_json = response.json()
                return res_json
            else:
                error_msg = f"Search Error: {response.status_code}"
                raise SearxngRequestError(error_msg)
        except Exception as e:
            error_msg = f"Search Error: {e}"
            raise SearxngRequestError(error_msg)

    @staticmethod
    def write_create_history(param_db: dict) -> str:
        api_token = param_db.get('api_token')
        query = param_db.get('query')
        result = param_db.get('result')
        status = param_db.get('status')
        error = param_db.get('error')
        start_time = param_db.get('start_time')
        created_at = param_db.get('created_at')
        cost_time = time.time() - start_time
        search = Searchxng(
            api_token=api_token,
            query=query,
            result=result,
            status=status,
            error=error,
            cost_time=cost_time,
            created_at=created_at,
            updated_at=datetime.now())

        db.session.add(search)
        db.session.commit()

        logger.info(f"SearchService.write_create_history: 成功写入searxngs记录")

        return search.id
