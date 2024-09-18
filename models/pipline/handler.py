from extensions.ext_database import db
from models import StringUUID


class HandlerModel(db.Model):
    __tablename__ = 'handler'
    __table_args__ = (
        db.PrimaryKeyConstraint('id', name='handler_pkey'),
    )
    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'))
    duration = db.Column(db.Integer, nullable=False, comment='剪辑时长（以秒为单位）')
    mode = db.Column(db.String(16), nullable=False, comment="剪辑模式")
    path = db.Column(db.String(255), nullable=True, comment='视频文件路径')
    description = db.Column(db.Text, nullable=True, comment='视频描述')
    tag = db.Column(db.String(255), nullable=False, comment="剪辑模式")
    # clip_cost_time = db.Column(db.Integer, nullable=True,comment='剪辑时间')
    # dscp_cost_time = db.Column(db.Integer, nullable=True,comment='生成描述时间')
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'),
                           comment='创建时间')
    # updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'),comment='更新时间')
    error = db.Column(db.Text, nullable=True)
    # described、clipped
    status = db.Column(db.String(16), nullable=False)
