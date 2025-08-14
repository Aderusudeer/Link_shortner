
from datetime import datetime, timezone
from sqlalchemy import func, Index
from app import db

class ShortURL(db.Model):
    __tablename__ = "short_urls"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), unique=True, nullable=False, index=True)
    original_url = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    expires_at = db.Column(db.DateTime, nullable=True)
    clicks = db.Column(db.Integer, nullable=False, default=0)
    last_accessed = db.Column(db.DateTime, nullable=True)
    creator_ip = db.Column(db.String(64), nullable=True)
    user_agent = db.Column(db.String(256), nullable=True)

    __table_args__ = (
        Index("ix_short_urls_created_at", created_at.desc()),
    )

    @property
    def is_expired(self):
        return self.expires_at is not None and self.expires_at < datetime.now(timezone.utc)
