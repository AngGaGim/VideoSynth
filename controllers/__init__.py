from flask import Blueprint

from libs.external_api import ExternalApi

bp = Blueprint('generate', __name__, url_prefix='/v1/video')
api = ExternalApi(bp)

from . import generator