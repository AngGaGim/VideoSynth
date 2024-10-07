from sqlalchemy import Enum

from extensions.ext_database import db
from models import StringUUID

class RPAServerTaskStatus(Enum):
    START = 'START'
    # 排队等待开始
    PENDING = 'PENDING'
    # 运行中
    RUNNING = 'RUNNING'
    # 完成
    FINISHED = 'FINISHED'
    # 取消
    CANCELLED = 'CANCELLED'
    # 中断
    INTERRUPT = 'INTERRUPT'
    # 匹配视频
    MATCHED='MATCHED'
    # 生成语音、字幕
    TTS = 'TTS'
    # 合成子视频
    MERGE = 'MERGE'
    # 子视频合成
    VIDEO = 'VIDEO'

class GeneratorTask(db.Model):
    __tablename__ = 'generator_tasks'
    __table_args__ = (
        db.PrimaryKeyConstraint('id', name='generator_pkey'),
    )
    # 任务id
    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'))
    # 入参
    inputs = db.Column(db.JSON, nullable=False)
    # 出参
    outputs = db.Column(db.JSON, nullable=True)
    # 片段
    fragment = db.Column(db.Integer, nullable=False,default=0)
    # 进度
    matched_progress = db.Column(db.Integer, nullable=False, default=0)
    tts_progress = db.Column(db.Integer, nullable=False, default=0)
    generated_progress = db.Column(db.Integer, nullable=False, default=0)

    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'),
                           comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'),
                           comment='更新时间')
    error = db.Column(db.Text, nullable=True)
    # 状态
    task_status = db.Column(db.String(16), nullable=True)


class GeneratorModel(db.Model):
    __tablename__ = 'generator'
    __table_args__ = (
        db.PrimaryKeyConstraint('id', name='generator_pkey'),
    )
    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'))
    # task_id
    task_id = db.Column(db.Text, nullable=False)
    number = db.Column(db.Integer, nullable=False)
    # 分句
    sub_text = db.Column(db.Text, nullable=True)
    # 匹配文件
    match_file = db.Column(db.Text, nullable=True)

    # 创建时间
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'),
                           comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'),
                           comment='更新时间')
    error = db.Column(db.Text, nullable=True)
    # 状态:start\matched\tts\generated
    status = db.Column(db.String(16), nullable=True)
