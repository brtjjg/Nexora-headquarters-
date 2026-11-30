import uuid
from datetime import datetime
from app.extensions import db


class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), unique=True)

    # ─── Personal Information ──────────────────────────────────────────
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    middle_name = db.Column(db.String(100))
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    personal_email = db.Column(db.String(255))
    phone = db.Column(db.String(50))
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(20))
    nationality = db.Column(db.String(100))
    national_id = db.Column(db.String(100))
    passport_number = db.Column(db.String(100))

    # ─── Employment Information ────────────────────────────────────────
    job_title = db.Column(db.String(200), nullable=False)
    employment_type = db.Column(db.String(50), default="full_time")
    # 'full_time', 'part_time', 'contract', 'intern', 'consultant'
    employment_status = db.Column(db.String(50), default="active", index=True)
    # 'pending_approval', 'active', 'on_leave', 'suspended', 'terminated', 'resigned'

    hire_date = db.Column(db.Date)
    probation_end_date = db.Column(db.Date)
    termination_date = db.Column(db.Date)
    termination_reason = db.Column(db.Text)

    # ─── Organization ──────────────────────────────────────────────────
    department_id = db.Column(db.String(36), db.ForeignKey("departments.id"))
    reporting_manager_id = db.Column(db.String(36), db.ForeignKey("employees.id"))
    office_id = db.Column(db.String(36), db.ForeignKey("offices.id"))

    # ─── Compensation (restricted access) ──────────────────────────────
    salary_amount = db.Column(db.Numeric(15, 2))
    salary_currency = db.Column(db.String(3), default="KES")
    salary_frequency = db.Column(db.String(20), default="monthly")
    bank_account_number = db.Column(db.String(100))
    bank_name = db.Column(db.String(100))

    # ─── Profile ───────────────────────────────────────────────────────
    profile_photo_url = db.Column(db.String(500))
    bio = db.Column(db.Text)

    # ─── Onboarding workflow ───────────────────────────────────────────
    invited_by = db.Column(db.String(36), db.ForeignKey("users.id"))
    invited_at = db.Column(db.DateTime)
    submitted_at = db.Column(db.DateTime)
    approved_by = db.Column(db.String(36), db.ForeignKey("users.id"))
    approved_at = db.Column(db.DateTime)
    rejection_reason = db.Column(db.Text)

    # ─── Audit ─────────────────────────────────────────────────────────
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # ─── Relationships ─────────────────────────────────────────────────
    user = db.relationship("User", foreign_keys=[user_id])
    department = db.relationship("Department", back_populates="employees", foreign_keys=[department_id])
    office = db.relationship("Office", back_populates="employees", foreign_keys=[office_id])
    reporting_manager = db.relationship(
        "Employee", remote_side=[id], foreign_keys=[reporting_manager_id], backref="direct_reports"
    )

    # ─── Serialization ─────────────────────────────────────────────────
    def to_dict_minimal(self):
        """For use in nested contexts (org chart, manager displays)."""
        return {
            "id": self.id,
            "employee_number": self.employee_number,
            "full_name": f"{self.first_name} {self.last_name}",
            "job_title": self.job_title,
            "profile_photo_url": self.profile_photo_url,
            "employment_status": self.employment_status,
        }

    def to_dict(self, include_salary=False):
        data = {
            "id": self.id,
            "employee_number": self.employee_number,
            "user_id": self.user_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "middle_name": self.middle_name,
            "full_name": f"{self.first_name} {self.last_name}",
            "email": self.email,
            "personal_email": self.personal_email,
            "phone": self.phone,
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "gender": self.gender,
            "nationality": self.nationality,
            "job_title": self.job_title,
            "employment_type": self.employment_type,
            "employment_status": self.employment_status,
            "hire_date": self.hire_date.isoformat() if self.hire_date else None,
            "probation_end_date": self.probation_end_date.isoformat() if self.probation_end_date else None,
            "termination_date": self.termination_date.isoformat() if self.termination_date else None,
            "department_id": self.department_id,
            "department": self.department.to_dict() if self.department else None,
            "reporting_manager_id": self.reporting_manager_id,
            "reporting_manager": self.reporting_manager.to_dict_minimal() if self.reporting_manager else None,
            "office_id": self.office_id,
            "office": self.office.to_dict() if self.office else None,
            "profile_photo_url": self.profile_photo_url,
            "bio": self.bio,
            "invited_at": self.invited_at.isoformat() if self.invited_at else None,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_salary:
            data["salary_amount"] = float(self.salary_amount) if self.salary_amount else None
            data["salary_currency"] = self.salary_currency
            data["salary_frequency"] = self.salary_frequency
            data["bank_name"] = self.bank_name
            data["bank_account_number"] = self.bank_account_number
        return data
