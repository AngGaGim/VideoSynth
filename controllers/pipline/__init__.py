from flask import Blueprint

from libs.external_api import ExternalApi

bp = Blueprint('pipline', __name__, url_prefix='/v1')
api = ExternalApi(bp)

from . import downloader
from . import handler
