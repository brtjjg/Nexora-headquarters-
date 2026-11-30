import uuid
from datetime import datetime
from app.extensions import db


class Office(db.Model):
    __tablename__ = "offices"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(200), nullable=False)
    office_type = db.Column(db.String(50), default="branch")
    # 'headquarters', 'regional', 'branch', 'remote_hub'

    # Location
    country = db.Column(db.String(100), nullable=False)
    city = db.Column(db.String(100))
    address = db.Column(db.Text)
    postal_code = db.Column(db.String(50))
    timezone = db.Column(db.String(50), default="Africa/Nairobi")

    # Contact
    phone = db.Column(db.String(50))
    email = db.Column(db.String(255))

    # Management
    manager_employee_id = db.Column(db.String(36), db.ForeignKey("employees.id"))

    # Status
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    opened_date = db.Column(db.Date)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    employees = db.relationship("Employee", back_populates="office", foreign_keys="Employee.office_id")
    manager = db.relationship("Employee", foreign_keys=[manager_employee_id], post_update=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "office_type": self.office_type,
            "country": self.country,
            "city": self.city,
            "address": self.address,
            "postal_code": self.postal_code,
            "timezone": self.timezone,
            "phone": self.phone,
            "email": self.email,
            "manager_employee_id": self.manager_employee_id,
            "manager": self.manager.to_dict_minimal() if self.manager else None,
            "is_active": self.is_active,
            "opened_date": self.opened_date.isoformat() if self.opened_date else None,
            "employee_count": len([e for e in self.employees if e.employment_status == "active"]),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
