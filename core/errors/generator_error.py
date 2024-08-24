from libs.exception import BaseHTTPException



class GeneratorRequestError(BaseHTTPException):
    error_code = 'generator_request_error'
    description = "generator request errors."
    code = 400