from libs.exception import BaseHTTPException



class DownloaderRequestError(BaseHTTPException):
    error_code = 'downloader_request_error'
    description = "downloader request errors."
    code = 400