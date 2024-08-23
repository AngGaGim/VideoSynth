from flask_restful import Resource, marshal, reqparse
from controllers.pipline.wraps import validate_token
from controllers.pipline import api
from fields.pipline.flux_fields import flux_result_fields
from services.pipline.flux_service import FluxService
from core.errors.pipline.flux_error import FluxRequestError
import time
from datetime import datetime
from tasks.pipline.flux_store_task import store_flux_task_queue



class FluxApi(Resource):

    @validate_token
    def post(self, api_token):
        parser = reqparse.RequestParser()
        parser.add_argument('messages', type=str, nullable=False, required=True, location='json')
        args = parser.parse_args()

        query = args.get('messages')
        param_db = {
            'api_token': api_token,
            'query': query,
            'result': '',
            'status': '',
            'error': '',
            'start_time': time.time(),
            'created_at': datetime.now()
        }
        try:
            result = FluxService.chat(query)
        except FluxRequestError as e:
            param_db['status'] = 'error'
            param_db['error'] = str(e.description)
            FluxService.write_create_history(param_db)
            raise FluxRequestError(str(e.description))
        except Exception as e:
            param_db['status'] = 'error'
            param_db['error'] = str(e)
            FluxService.write_create_history(param_db)
            raise FluxRequestError(str(e))

        param_db['status'] = 'success'
        param_db['result'] = result
        flux_id = FluxService.write_create_history(param_db)

        # 异步保存Flux任务到队列
        store_flux_task_queue.delay(api_token, flux_id)

        return marshal({'img_after_src': result}, flux_result_fields)


api.add_resource(FluxApi, '/pipline/flux/create')


