"""Generate unique, human-readable identifiers."""
from datetime import datetime
from sqlalchemy import func
from app.extensions import db


def generate_employee_number():
    """Format: NEX-YYYY-NNNN (e.g. NEX-2025-0042)."""
    from app.models.employee import Employee

    year = datetime.utcnow().year
    prefix = f"NEX-{year}-"

    last = (
        Employee.query.filter(Employee.employee_number.like(f"{prefix}%"))
        .order_by(Employee.employee_number.desc())
        .first()
    )

    if last:
        try:
            seq = int(last.employee_number.split("-")[-1]) + 1
        except (ValueError, IndexError):
            seq = 1
    else:
        seq = 1

    return f"{prefix}{seq:04d}"


def generate_meeting_number():
    """Format: MTG-YYYY-NNNN."""
    from app.models.company import CompanyProfile  # placeholder — will use Meeting model later

    year = datetime.utcnow().year
    prefix = f"MTG-{year}-"

    # Meeting model not yet implemented — count audit entries as proxy
    from app.models.audit import AuditLog
    count = AuditLog.query.filter(
        AuditLog.entity_type == "meeting",
        AuditLog.action == "create",
    ).count() + 1
    return f"{prefix}{count:04d}"


def generate_task_number():
    """Format: TSK-YYYY-NNNN."""
    year = datetime.utcnow().year
    from app.models.audit import AuditLog
    count = AuditLog.query.filter(
        AuditLog.entity_type == "task",
        AuditLog.action == "create",
    ).count() + 1
    return f"TSK-{year}-{count:04d}"
