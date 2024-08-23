from extensions.ext_database import db
from models import StringUUID


class DownloaderModel(db.Model):
    __tablename__ = 'downloader'
    __table_args__ = (
        db.PrimaryKeyConstraint('id', name='downloader_pkey'),
    )
    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'))
    # 关键词
    keyword = db.Column(db.String(50), nullable=False)
    # # 衍生关键词
    related_keyword=db.Column(db.String(255), nullable=False)
    # # 视频源：pexels\youtube
    source_url = db.Column(db.String(255), nullable=False)
    # # 视频url
    download_url = db.Column(db.Integer, nullable=False)
    # # 下载状态
    status=db.Column(db.String(16), nullable=False)
    # # 存储路径
    download_path=db.Column(db.String(255), nullable=False)
    # # 下载时长
    cost_time = db.Column(db.Integer, nullable=False)
    # # 更新时间
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'))
    # # 创建时间
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'))
    # # 错误信息
    error = db.Column(db.Text, nullable=True)
