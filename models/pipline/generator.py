from extensions.ext_database import db
from models import StringUUID

class GeneratorModel(db.Model):
    __tablename__ = 'generator'
    __table_args__ = (
        db.PrimaryKeyConstraint('id', name='generator_pkey'),
    )
    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'))
    # task_id
    task_id = db.Column(StringUUID, nullable=False)
    number = db.Column(db.Integer, nullable=False)
    # 分句
    sub_text=db.Column(db.Text, nullable=True)
    # 匹配文件
    match_file=db.Column(db.Text, nullable=True)

    # 创建时间
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'),comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'),comment='更新时间')
    error = db.Column(db.Text, nullable=True)
    # 状态:start\matched\tts\generated
    status = db.Column(db.String(16), nullable=True)