from libs.exception import BaseHTTPException


class ApiKeyNotFoundError(BaseHTTPException):
    error_code = 'api_key_not_found'
    description = "API密钥不存在"
    code = 404


class ApiKeyOverMaxCount(BaseHTTPException):
    error_code = 'api_key_over_max_count'
    description = "API密钥数量超过限制"
    code = 400


class ApiKeyNameEmptyError(BaseHTTPException):
    error_code = 'api_key_name_empty'
    description = "API密钥名称不能为空"
    code = 400


class ApiKeyNameDuplicateError(BaseHTTPException):
    error_code = 'api_key_name_duplicate'
    description = "API密钥名称重复"
    code = 409
