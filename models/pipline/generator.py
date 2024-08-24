from extensions.ext_database import db
from models import StringUUID

class GeneratorModel(db.Model):
    __tablename__ = 'generator'
    __table_args__ = (
        db.PrimaryKeyConstraint('id', name='generator_pkey'),
    )
    # 任务id
    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'))
    # 匹配结果
    zh_matches = db.Column(db.JSON, nullable=True)
    en_matches = db.Column(db.JSON, nullable=True)

    # 生成路径
    video_path=db.Column(db.String(255), nullable=True)

    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'),comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'),comment='更新时间')
    error = db.Column(db.Text, nullable=True)
    # 状态:start\matched\tts\generated
    status = db.Column(db.String(16), nullable=True)