from libs.exception import BaseHTTPException


class SearxngRequestError(BaseHTTPException):
    error_code = 'search_request_error'
    description = "Tool searxng request error."
    code = 400
