from libs.exception import BaseHTTPException



class HandlerRequestError(BaseHTTPException):
    error_code = 'handler_request_error'
    description = "handler request errors."
    code = 400