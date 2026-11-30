import uuid
from datetime import datetime
from app.extensions import db


class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(200), nullable=False)
    code = db.Column(db.String(50), unique=True)
    description = db.Column(db.Text)

    # Hierarchy
    parent_department_id = db.Column(db.String(36), db.ForeignKey("departments.id"))

    # Leadership
    head_employee_id = db.Column(db.String(36), db.ForeignKey("employees.id"))

    # Budget
    cost_center = db.Column(db.String(50))
    budget_amount = db.Column(db.Numeric(15, 2))
    budget_currency = db.Column(db.String(3), default="KES")

    is_active = db.Column(db.Boolean, default=True, nullable=False)
    display_order = db.Column(db.Integer, default=0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    parent = db.relationship("Department", remote_side=[id], backref="children")
    head = db.relationship("Employee", foreign_keys=[head_employee_id], post_update=True)
    employees = db.relationship(
        "Employee", back_populates="department", foreign_keys="Employee.department_id"
    )

    def to_dict(self, include_children=False):
        data = {
            "id": self.id,
            "name": self.name,
            "code": self.code,
            "description": self.description,
            "parent_department_id": self.parent_department_id,
            "head_employee_id": self.head_employee_id,
            "head": self.head.to_dict_minimal() if self.head else None,
            "cost_center": self.cost_center,
            "budget_amount": float(self.budget_amount) if self.budget_amount else None,
            "budget_currency": self.budget_currency,
            "is_active": self.is_active,
            "display_order": self.display_order,
            "employee_count": len([e for e in self.employees if e.employment_status == "active"]),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_children:
            data["children"] = [c.to_dict(include_children=True) for c in self.children]
        return data
