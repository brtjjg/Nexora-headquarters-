from datetime import datetime, date, timedelta
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.models.employee import Employee
from app.models.department import Department
from app.models.office import Office
from app.models.platform import Platform
from app.models.company import CompanyProfile
from app.models.audit import AuditLog

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/executive", methods=["GET"])
@jwt_required()
def executive_dashboard():
    """Aggregated stats for the CEO dashboard."""
    profile = CompanyProfile.query.first()

    # Employee stats
    total_employees = Employee.query.filter(
        Employee.employment_status.in_(["active", "on_leave"])
    ).count()
    pending_approvals = Employee.query.filter_by(
        employment_status="pending_approval"
    ).count()

    # Structure
    total_departments = Department.query.filter_by(is_active=True).count()
    total_offices = Office.query.filter_by(is_active=True).count()
    total_platforms = Platform.query.filter_by(is_active=True).count()

    # Recent activity (last 10 audit entries)
    recent = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(10).all()

    # Headcount by department (for chart)
    dept_breakdown = []
    for dept in Department.query.filter_by(is_active=True).all():
        count = Employee.query.filter_by(
            department_id=dept.id,
            employment_status="active",
        ).count()
        dept_breakdown.append({
            "id": dept.id,
            "name": dept.name,
            "count": count,
        })

    # Headcount by office
    office_breakdown = []
    for office in Office.query.filter_by(is_active=True).all():
        count = Employee.query.filter_by(
            office_id=office.id,
            employment_status="active",
        ).count()
        office_breakdown.append({
            "id": office.id,
            "name": office.name,
            "country": office.country,
            "count": count,
        })

    return jsonify({
        "company": {
            "name": profile.display_name if profile else "Nexora Technologies",
            "city": profile.hq_city if profile else None,
            "country": profile.hq_country if profile else None,
            "has_pending_profile_changes": bool(profile and profile.pending_changes),
        },
        "stats": {
            "total_employees": total_employees,
            "pending_approvals": pending_approvals,
            "total_departments": total_departments,
            "total_offices": total_offices,
            "total_platforms": total_platforms,
        },
        "department_breakdown": dept_breakdown,
        "office_breakdown": office_breakdown,
        "recent_activity": [
            {
                "id": a.id,
                "action": a.action,
                "entity_type": a.entity_type,
                "entity_id": a.entity_id,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in recent
        ],
    })
