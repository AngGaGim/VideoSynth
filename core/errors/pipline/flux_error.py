from libs.exception import BaseHTTPException


class FluxRequestError(BaseHTTPException):
    error_code = 'flux_request_error'
    description = "Tool Flux request error."
    code = 400
