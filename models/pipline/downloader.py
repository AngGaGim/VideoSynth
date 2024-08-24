from extensions.ext_database import db
from models import StringUUID


class DownloaderModel(db.Model):
    __tablename__ = 'downloader'
    __table_args__ = (
        db.PrimaryKeyConstraint('id', name='downloader_pkey'),
    )
    # 任务id
    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'))
    # 关键词
    keyword = db.Column(db.String(50), nullable=False)
    # 衍生关键词
    related_keyword=db.Column(db.String(255), nullable=True)
    # 视频源url
    source_url = db.Column(db.String(255), nullable=True)
    # 任务状态
    status=db.Column(db.String(16), nullable=True)
    # 下载数
    video_numbers=db.Column(db.Integer, nullable=False,default=0)
    # 耗时
    cost_time = db.Column(db.Numeric(10,2), nullable=False)
    # 更新时间
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'))
    # 创建时间
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'))
    # 错误信息
    error = db.Column(db.Text, nullable=True)
