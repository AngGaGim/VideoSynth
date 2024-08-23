from flask_restful import Resource, fields, marshal, reqparse

from extensions.ext_database import db
from libs.helper import TimestampField
from models.api import ApiToken
from controllers.console.error import (
    ApiKeyNotFoundError,
    ApiKeyNameEmptyError,
    ApiKeyNameDuplicateError
)
from . import api

api_key_fields = {
    'id': fields.String,
    'type': fields.String,
    'name': fields.String,
    'token': fields.String,
    'last_used_at': TimestampField,
    'created_at': TimestampField
}


class BaseApiKeyListResource(Resource):
    method_decorators = []

    resource_type = 'base'
    resource_name = 'Base'
    token_prefix = 'sk-'
    max_keys = 1000

    def after_request(self, resp):
        resp.headers['Access-Control-Allow-Origin'] = '*'
        resp.headers['Access-Control-Allow-Credentials'] = 'true'
        return resp

    def get(self):
        keys = ApiToken.query.filter(ApiToken.type == self.resource_type).all()

        key_list = [marshal(key, api_key_fields) for key in keys]

        return {
            'data': key_list,
            'code': 0,
            'msg': 'success'
        }, 200

    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('name', type=str, nullable=True, required=False, location='json')
        args = parser.parse_args()
        name = args.get('name')

        if not name or len(name) < 1:
            raise ApiKeyNameEmptyError("API key名称不能为空")

        name_count = ApiToken.query.filter(ApiToken.name == name).count()
        if name_count > 0:
            raise ApiKeyNameDuplicateError("API key名称已存在")

        key = ApiToken.generate_api_key(self.token_prefix, 48)
        api_token = ApiToken(
            type=self.resource_type,
            name=name,
            token=key
        )
        db.session.add(api_token)
        db.session.commit()

        token = marshal(api_token, api_key_fields)

        return {
            'data': token,
            'code': 0,
            'msg': 'success'
        }, 201


class BaseApiKeyResource(Resource):
    method_decorators = []

    resource_type = 'base'

    def after_request(self, resp):
        resp.headers['Access-Control-Allow-Origin'] = '*'
        resp.headers['Access-Control-Allow-Credentials'] = 'true'
        return resp

    def delete(self, api_key_id):
        api_key_id = str(api_key_id)

        key = ApiToken.query.filter(ApiToken.type == self.resource_type,
                                    ApiToken.id == api_key_id).first()

        if key is None:
            raise ApiKeyNotFoundError("API key不存在")

        db.session.delete(key)
        db.session.commit()

        return {
            'data': True,
            'code': 0,
            'msg': 'success'
        }, 204


api.add_resource(BaseApiKeyListResource, '/api-keys')
api.add_resource(BaseApiKeyResource, '/api-keys/<uuid:api_key_id>')
