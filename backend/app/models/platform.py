import uuid
from datetime import datetime
from app.extensions import db


class Platform(db.Model):
    __tablename__ = "platforms"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    platform_type = db.Column(db.String(50))
    status = db.Column(db.String(50), default="active")
    # 'active', 'development', 'planned', 'deprecated'

    api_base_url = db.Column(db.String(255))
    api_key_hash = db.Column(db.String(255))
    logo_url = db.Column(String(500)) if False else db.Column(db.String(500))

    launch_date = db.Column(db.Date)
    owner_department_id = db.Column(db.String(36), db.ForeignKey("departments.id"))

    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "platform_type": self.platform_type,
            "status": self.status,
            "logo_url": self.logo_url,
            "launch_date": self.launch_date.isoformat() if self.launch_date else None,
            "is_active": self.is_active,
        }
