from flask_restful import Resource, marshal, reqparse
from flask import jsonify
from controllers.pipline.wraps import validate_token
from controllers.pipline import api
from core.errors.pipline.searxng_error import SearxngRequestError
from services.pipline.searxng_service import SearchxngService
import time
from datetime import datetime

def validate_query(query):
    if not query:
        raise SearxngRequestError('Query is empty')
    query=query.strip()
    if len(query)<1:
        raise SearxngRequestError('Query is empty')
    return query


class SearxngApi(Resource):

    @validate_token
    def get(self,api_token):
        parser = reqparse.RequestParser()
        parser.add_argument('query', type=validate_query, nullable=False, required=True, location='form')
        args = parser.parse_args()
        query=args.get('query')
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
            result=SearchxngService.search(query,param_db)
        except SearxngRequestError as e:
            param_db['status'] = 'error'
            param_db['error'] = str(e.description)
            SearchxngService.write_create_history(param_db)
            raise SearxngRequestError(str(e.description))
        except Exception as e:
            param_db['status'] = 'error'
            param_db['error'] = str(e)
            SearchxngService.write_create_history(param_db)
            raise SearxngRequestError(str(e))

        param_db['status'] = 'success'
        param_db['result'] = result
        SearchxngService.write_create_history(param_db)
        return jsonify(result)


api.add_resource(SearxngApi, '/pipline/searxng/create')
