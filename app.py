import os
from dotenv import load_dotenv
load_dotenv()
if not os.environ.get("DEBUG") or os.environ.get("DEBUG").lower() != 'true':
    from gevent import monkey

    monkey.patch_all()

    import grpc.experimental.gevent

    grpc.experimental.gevent.init_gevent()

import json
import logging
import sys
import time
import warnings
from logging.handlers import RotatingFileHandler

from flask import Flask, Response
from flask_cors import CORS

from config import Config

# DO NOT REMOVE BELOW
from extensions import (
    ext_celery,
    ext_compress,
    ext_database,
    ext_login,
    ext_mail,
    ext_migrate,
    ext_redis,
    ext_sentry,
)
from extensions.ext_database import db
from extensions.ext_login import login_manager

# 导入表配置

# DO NOT REMOVE ABOVE


warnings.simplefilter("ignore", ResourceWarning)

# fix windows platform
if os.name == "nt":
    os.system('tzutil /s "Asia/Shanghai"')
else:
    os.environ['TZ'] = 'Asia/Shanghai'
    time.tzset()


class App(Flask):
    pass


# -------------
# Configuration
# -------------


config_type = os.getenv('EDITION', default='SELF_HOSTED')  # ce edition first


# ----------------------------
# Application Factory Function
# ----------------------------


def create_app() -> Flask:
    app = App(__name__)
    app.config.from_object(Config())

    app.secret_key = app.config['SECRET_KEY']

    log_handlers = None
    log_file = app.config.get('LOG_FILE')
    if log_file:
        log_dir = os.path.dirname(log_file)
        os.makedirs(log_dir, exist_ok=True)
        log_handlers = [
            RotatingFileHandler(
                filename=log_file,
                maxBytes=1024 * 1024 * 1024,
                backupCount=5
            ),
            logging.StreamHandler(sys.stdout)
        ]

    logging.basicConfig(
        level=app.config.get('LOG_LEVEL'),
        format=app.config.get('LOG_FORMAT'),
        datefmt=app.config.get('LOG_DATEFORMAT'),
        handlers=log_handlers
    )

    initialize_extensions(app)
    register_blueprints(app)

    return app


def initialize_extensions(app):
    # Since the application instance is now created, pass it to each Flask
    # extension instance to bind it to the Flask application instance (app)
    ext_compress.init_app(app)
    ext_database.init_app(app)
    ext_migrate.init(app, db)
    ext_redis.init_app(app)
    ext_celery.init_app(app)
    ext_login.init_app(app)
    ext_mail.init_app(app)
    ext_sentry.init_app(app)


@login_manager.unauthorized_handler
def unauthorized_handler():
    """Handle unauthorized requests."""
    return Response(json.dumps({
        'code': 'unauthorized',
        'message': "Unauthorized."
    }), status=401, content_type="application/json")


# register blueprint routers
def register_blueprints(app):
    from controllers.pipline import bp as pipline_app_bp
    from controllers import bp as generate_bp
    CORS(pipline_app_bp,
         allow_headers=['Content-Type', 'Authorization', 'X-App-Code'],
         methods=['GET', 'PUT', 'POST', 'DELETE', 'OPTIONS', 'PATCH']
         )
    app.register_blueprint(pipline_app_bp)

    CORS(generate_bp,
         allow_headers=['Content-Type', 'Authorization', 'X-App-Code'],
         methods=['GET', 'PUT', 'POST', 'DELETE', 'OPTIONS', 'PATCH']
         )
    app.register_blueprint(generate_bp)

# create app
# app = create_app()
app = App(__name__)
app.config.from_object(Config())

app.secret_key = app.config['SECRET_KEY']

log_handlers = None
log_file = app.config.get('LOG_FILE')
if log_file:
    log_dir = os.path.dirname(log_file)
    os.makedirs(log_dir, exist_ok=True)
    log_handlers = [
        RotatingFileHandler(
            filename=log_file,
            maxBytes=1024 * 1024 * 1024,
            backupCount=5
        ),
        logging.StreamHandler(sys.stdout)
    ]

logging.basicConfig(
    level=app.config.get('LOG_LEVEL'),
    format=app.config.get('LOG_FORMAT'),
    datefmt=app.config.get('LOG_DATEFORMAT'),
    handlers=log_handlers
)

initialize_extensions(app)
celery = app.extensions["celery"]
register_blueprints(app)


if app.config['TESTING']:
    print("App is running in TESTING mode")



@app.after_request
def after_request(response):
    """Add Version headers to the response."""
    response.set_cookie('remember_token', '', expires=0)
    response.headers.add('X-Env', app.config['DEPLOY_ENV'])
    return response


# 测试
# from schedule.crawl_task import crawl_schedule_task
# @app.route('/start_task')
# def start_task():
#     crawl_schedule_task.delay({})
#     return 'Task started!'




if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
