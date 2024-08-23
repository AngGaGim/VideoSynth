from extensions.ext_database import db
from models import StringUUID


class Flux(db.Model):
    __tablename__ = 'fluxes'
    __table_args__ = (
        db.PrimaryKeyConstraint('id', name='flux_pkey'),
    )

    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'))
    api_token = db.Column(db.String(255), nullable=False)
    query = db.Column(db.Text, nullable=False)
    result = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(16), nullable=False)
    error = db.Column(db.Text, nullable=True)
    cost_time = db.Column(db.Integer, nullable=False)
    oss_bucket = db.Column(db.String(255), nullable=True)
    oss_path = db.Column(db.String(2048), nullable=True)
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'))
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('CURRENT_TIMESTAMP(0)'))
