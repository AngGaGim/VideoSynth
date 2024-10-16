from libs.exception import BaseHTTPException



class GeneratorRequestError(BaseHTTPException):
    error_code = 'generator_request_error'
    description = "generator request errors."
    code = 400

class GeneratorTaskQueryError(BaseHTTPException):
    error_code = 'generator_task_query_error'
    description = "generator task query errors."
    code = 400