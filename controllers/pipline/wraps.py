from collections.abc import Callable
from datetime import datetime, timezone
from enum import Enum
from functools import wraps
from typing import Optional

from flask import request
from pydantic import BaseModel
from werkzeug.exceptions import Unauthorized

from extensions.ext_database import db
from models.api import ApiToken
import logging

logger = logging.getLogger(__name__)


class WhereisUserArg(Enum):
    """
    Enum for whereis_user_arg.
    """
    QUERY = 'query'
    JSON = 'json'
    FORM = 'form'


class FetchUserArg(BaseModel):
    fetch_from: WhereisUserArg
    required: bool = False


def validate_token(view: Optional[Callable] = None):
    def decorator(view_func):
        @wraps(view_func)
        def decorated_view(*args, **kwargs):
            api_token = validate_and_get_api_token('base')
            api_token = api_token.token

            return view_func(api_token=api_token, *args, **kwargs)

        return decorated_view

    if view is None:
        return decorator
    else:
        return decorator(view)


def validate_and_get_api_token(scope=None):
    """
    Validate and get API token.
    """
    auth_header = request.headers.get('Authorization')
    logger.info(f"auth_header: {auth_header}")

    if not auth_header:
        # todo: 临时避免调用报401，rag调用有bug
        auth_header = f"Bearer sk-tuHWmKvCL6yMQMr8VsB36274WZTGSuTLpHnpwfTc9XvxVdJP"

    if auth_header is None or ' ' not in auth_header:
        raise Unauthorized("Authorization header must be provided and start with 'Bearer'")

    auth_scheme, auth_token = auth_header.split(None, 1)
    auth_scheme = auth_scheme.lower()

    if auth_scheme != 'bearer':
        raise Unauthorized("Authorization scheme must be 'Bearer'")

    api_token = db.session.query(ApiToken).filter(
        ApiToken.token == auth_token,
        ApiToken.type == scope,
    ).first()

    if not api_token:
        raise Unauthorized("Access token is invalid")

    api_token.last_used_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.session.commit()

    return api_token
