"""Business logic for employee lifecycle."""
from datetime import datetime
from app.extensions import db
from app.models.employee import Employee
from app.models.user import User
from app.utils.id_generator import generate_employee_number


def invite_employee(data: dict, inviter: User) -> Employee:
    """Create a pending employee record. No user account yet."""
    employee = Employee(
        employee_number=generate_employee_number(),
        first_name=data["first_name"],
        last_name=data["last_name"],
        email=data["email"].lower().strip(),
        phone=data.get("phone"),
        job_title=data.get("job_title", "Employee"),
        employment_type=data.get("employment_type", "full_time"),
        employment_status="pending_approval",
        department_id=data.get("department_id"),
        office_id=data.get("office_id"),
        reporting_manager_id=data.get("reporting_manager_id"),
        hire_date=datetime.fromisoformat(data["hire_date"]).date()
        if data.get("hire_date") else None,
        invited_by=inviter.id,
        invited_at=datetime.utcnow(),
    )
    db.session.add(employee)
    db.session.commit()
    return employee


def approve_employee(employee_id: str, approver: User) -> Employee:
    """Approve a pending employee and create their user account."""
    employee = Employee.query.get(employee_id)
    if not employee:
        raise ValueError("Employee not found")
    if employee.employment_status != "pending_approval":
        raise ValueError(f"Cannot approve employee in status {employee.employment_status}")

    # Check email not already used by another user
    existing = User.query.filter_by(email=employee.email).first()
    if existing:
        raise ValueError("A user with this email already exists")

    # Create user account
    user = User(
        email=employee.email,
        full_name=f"{employee.first_name} {employee.last_name}",
        role="employee",
        is_active=True,
    )
    # Temporary password — should trigger reset flow in production
    user.set_password("ChangeMe123!")
    db.session.add(user)
    db.session.flush()  # get user.id

    employee.user_id = user.id
    employee.employment_status = "active"
    employee.approved_by = approver.id
    employee.approved_at = datetime.utcnow()
    db.session.commit()
    return employee


def reject_employee(employee_id: str, reason: str, rejector: User) -> Employee:
    employee = Employee.query.get(employee_id)
    if not employee:
        raise ValueError("Employee not found")
    if employee.employment_status != "pending_approval":
        raise ValueError(f"Cannot reject employee in status {employee.employment_status}")

    employee.employment_status = "rejected"
    employee.rejection_reason = reason
    employee.approved_by = rejector.id
    employee.approved_at = datetime.utcnow()
    db.session.commit()
    return employee


def terminate_employee(employee_id: str, reason: str, terminator: User, termination_date=None):
    employee = Employee.query.get(employee_id)
    if not employee:
        raise ValueError("Employee not found")

    employee.employment_status = "terminated"
    employee.termination_date = termination_date or datetime.utcnow().date()
    employee.termination_reason = reason

    # Disable user account
    if employee.user_id:
        user = User.query.get(employee.user_id)
        if user:
            user.is_active = False

    db.session.commit()
    return employee


def get_org_tree():
    """Return the full organizational tree as nested dicts."""
    employees = Employee.query.filter(
        Employee.employment_status == "active"
    ).all()

    by_manager = {}
    for emp in employees:
        mgr = emp.reporting_manager_id or "__root__"
        by_manager.setdefault(mgr, []).append(emp)

    def build(manager_id):
        return [
            {
                **emp.to_dict_minimal(),
                "department": emp.department.name if emp.department else None,
                "office": emp.office.name if emp.office else None,
                "direct_reports": build(emp.id),
            }
            for emp in by_manager.get(manager_id, [])
        ]

    return build("__root__")
