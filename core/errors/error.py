from libs.exception import BaseHTTPException


class ToolError(BaseHTTPException):
    error_code = 'tool_error'
    description = "Tool error."
    code = 400
