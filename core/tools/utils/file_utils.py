import mimetypes
import re
from io import BytesIO

import requests
from werkzeug.datastructures import FileStorage


def download_and_convert_to_filestorage(url: str, filename=None) -> FileStorage:
    # 下载文件
    response = requests.get(url)
    response.raise_for_status()  # 如果请求失败，这将引发异常

    # 获取合适的文件名
    filename = get_appropriate_filename(response, url, filename)

    # 创建一个 BytesIO 对象来存储文件内容
    file_content = BytesIO(response.content)

    # 创建 FileStorage 对象
    file_storage = FileStorage(
        stream=file_content,
        filename=filename,
        content_type=response.headers.get('Content-Type'),
    )

    return file_storage


def get_appropriate_filename(response, url, provided_filename):
    if provided_filename and '.' in provided_filename:
        return provided_filename

    # 尝试从 Content-Disposition 头中获取文件名
    content_disposition = response.headers.get('Content-Disposition')
    if content_disposition:
        filename_match = re.search(r'filename="?(.+)"?', content_disposition)
        if filename_match:
            return filename_match.group(1)

    # 从 URL 中提取文件名
    url_filename = url.split("/")[-1]
    if '.' in url_filename:
        return url_filename

    # 使用内容类型生成一个默认文件名
    content_type = response.headers.get('Content-Type', '').split(';')[0]
    ext = mimetypes.guess_extension(content_type) or ''
    return f"downloaded_file{ext}"
