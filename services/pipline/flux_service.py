import logging
import time
from core.errors.pipline.flux_error import FluxRequestError
from extensions.ext_database import db
from models.pipline.flux import Flux
import requests
from datetime import datetime

logger = logging.getLogger(__name__)

FLUX_API_URL = 'https://flux1.ai/api'


class FluxService:
    @staticmethod
    def chat(messages: str) -> str:
        url = f"{FLUX_API_URL}/chat"
        try:
            if not messages or len(messages) < 1:
                raise FluxRequestError("Messages is empty")

            payload = {
                'messages': messages
            }
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                res_json = response.json()
                prompt = res_json.get('data')
                return FluxService._predictions(prompt)
            else:
                error_msg = f"Chat Error: {response.status_code}"
                raise FluxRequestError(error_msg)
        except Exception as e:
            error_msg = f"Chat Error: {str(e)}"
            raise FluxRequestError(error_msg)

    @staticmethod
    def _predictions(prompt: str) -> str:
        url = f"{FLUX_API_URL}/predictions"
        try:
            payload = {
                "prompt": prompt,
                "width": 1024,
                "height": 1024
            }
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                res_json = response.json()
                replicate_id = res_json.get('replicateId')
                return FluxService._result(replicate_id)
            else:
                raise FluxRequestError(f'Predictions Error: {response.status_code}')
        except Exception as e:
            raise FluxRequestError(f"Predictions Error: {str(e)}")

    @staticmethod
    def _result(replicate_id: str) -> str:
        url = f"{FLUX_API_URL}/result/{replicate_id}"
        while True:
            try:
                response = requests.get(url)
                if response.status_code == 200:
                    res_json = response.json()

                    if res_json.get('status') == 1:
                        img_after_src = res_json.get('imgAfterSrc')
                        return img_after_src
                    else:
                        time.sleep(1)
                else:
                    raise FluxRequestError(f'Result Error: {response.status_code}')
            except Exception as e:
                raise FluxRequestError(f"Result Error: {str(e)}")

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

        flux = Flux(
            api_token=api_token,
            query=query,
            result=result,
            status=status,
            error=error,
            cost_time=cost_time,
            created_at=created_at,
            updated_at=datetime.now())

        db.session.add(flux)
        db.session.commit()

        logger.info(f"FluxService.write_create_history: 成功写入flux记录")
        return flux.id
