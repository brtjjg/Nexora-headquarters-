from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models.employee import Employee
from app.models.user import User
from app.utils.decorators import role_required, get_current_user
from app.services.audit_service import log_action
from app.services.employee_service import (
    invite_employee,
    approve_employee,
    reject_employee,
    terminate_employee,
    get_org_tree,
)

employees_bp = Blueprint("employees", __name__)

HR_ROLES = ("ceo", "admin", "executive", "hr_manager")


@employees_bp.route("", methods=["GET"])
@jwt_required()
def list_employees():
    query = Employee.query

    # Filters
    status = request.args.get("status")
    if status:
        query = query.filter_by(employment_status=status)

    dept = request.args.get("department_id")
    if dept:
        query = query.filter_by(department_id=dept)

    office = request.args.get("office_id")
    if office:
        query = query.filter_by(office_id=office)

    search = request.args.get("q")
    if search:
        like = f"%{search}%"
        query = query.filter(
            db.or_(
                Employee.first_name.ilike(like),
                Employee.last_name.ilike(like),
                Employee.email.ilike(like),
                Employee.employee_number.ilike(like),
                Employee.job_title.ilike(like),
            )
        )

    employees = query.order_by(Employee.last_name, Employee.first_name).all()

    return jsonify({
        "employees": [e.to_dict() for e in employees],
        "total": len(employees),
    })


@employees_bp.route("/<employee_id>", methods=["GET"])
@jwt_required()
def get_employee(employee_id):
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({"error": "not_found"}), 404

    user = get_current_user()
    # Only HR/execs see salary. Self can see own salary.
    include_salary = (
        user.role in HR_ROLES
        or (employee.user_id and employee.user_id == user.id)
    )
    return jsonify({"employee": employee.to_dict(include_salary=include_salary)})


@employees_bp.route("/invite", methods=["POST"])
@jwt_required()
@role_required(*HR_ROLES)
def invite():
    data = request.get_json() or {}
    if not data.get("first_name") or not data.get("last_name") or not data.get("email"):
        return jsonify({"error": "validation", "message": "first_name, last_name, email required"}), 400

    # Check email is not already used
    if Employee.query.filter_by(email=data["email"].lower().strip()).first():
        return jsonify({"error": "conflict", "message": "Email already in use"}), 409

    user = get_current_user()
    try:
        employee = invite_employee(data, user)
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "invite_failed", "message": str(e)}), 400

    log_action(user.id, "invite", "employee", employee.id,
               new_values={"email": employee.email, "job_title": employee.job_title})
    return jsonify({"employee": employee.to_dict()}), 201


@employees_bp.route("/<employee_id>/approve", methods=["POST"])
@jwt_required()
@role_required("ceo", "admin", "executive")
def approve(employee_id):
    user = get_current_user()
    try:
        employee = approve_employee(employee_id, user)
    except ValueError as e:
        return jsonify({"error": "cannot_approve", "message": str(e)}), 400

    log_action(user.id, "approve", "employee", employee.id)
    return jsonify({"employee": employee.to_dict()})


@employees_bp.route("/<employee_id>/reject", methods=["POST"])
@jwt_required()
@role_required("ceo", "admin", "executive")
def reject(employee_id):
    data = request.get_json() or {}
    reason = data.get("reason", "No reason provided")
    user = get_current_user()
    try:
        employee = reject_employee(employee_id, reason, user)
    except ValueError as e:
        return jsonify({"error": "cannot_reject", "message": str(e)}), 400

    log_action(user.id, "reject", "employee", employee.id,
               new_values={"reason": reason})
    return jsonify({"employee": employee.to_dict()})


@employees_bp.route("/<employee_id>", methods=["PUT"])
@jwt_required()
@role_required(*HR_ROLES)
def update_employee(employee_id):
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({"error": "not_found"}), 404

    data = request.get_json() or {}
    user = get_current_user()

    editable = {
        "first_name", "last_name", "middle_name", "email", "personal_email",
        "phone", "date_of_birth", "gender", "nationality",
        "job_title", "employment_type", "employment_status",
        "department_id", "office_id", "reporting_manager_id",
        "hire_date", "probation_end_date", "bio",
        "salary_amount", "salary_currency", "salary_frequency",
        "bank_name", "bank_account_number",
    }

    old_values = {}
    for field in editable:
        if field in data:
            old_values[field] = str(getattr(employee, field, ""))
            value = data[field]
            if field in ("date_of_birth", "hire_date", "probation_end_date") and value:
                from datetime import date
                value = date.fromisoformat(value)
            setattr(employee, field, value)

    db.session.commit()
    log_action(user.id, "update", "employee", employee.id,
               old_values=old_values, new_values=data)
    return jsonify({"employee": employee.to_dict(include_salary=True)})


@employees_bp.route("/<employee_id>/terminate", methods=["POST"])
@jwt_required()
@role_required("ceo", "admin")
def terminate(employee_id):
    data = request.get_json() or {}
    user = get_current_user()
    try:
        from datetime import date
        term_date = date.fromisoformat(data["termination_date"]) if data.get("termination_date") else None
        employee = terminate_employee(
            employee_id,
            data.get("reason", "Not specified"),
            user,
            term_date,
        )
    except ValueError as e:
        return jsonify({"error": "cannot_terminate", "message": str(e)}), 400

    log_action(user.id, "terminate", "employee", employee.id,
               new_values={"reason": data.get("reason")})
    return jsonify({"employee": employee.to_dict()})


@employees_bp.route("/<employee_id>/photo", methods=["POST"])
@jwt_required()
@role_required(*HR_ROLES)
def upload_photo(employee_id):
    from app.services.storage import save_upload
    employee = Employee.query.get(employee_id)
    if not employee:
        return jsonify({"error": "not_found"}), 404

    if "file" not in request.files:
        return jsonify({"error": "no_file"}), 400

    try:
        result = save_upload(request.files["file"], subfolder="employees")
    except ValueError as e:
        return jsonify({"error": "invalid_file", "message": str(e)}), 400

    employee.profile_photo_url = result["url"]
    db.session.commit()
    return jsonify({"profile_photo_url": employee.profile_photo_url})


@employees_bp.route("/org-chart", methods=["GET"])
@jwt_required()
def org_chart():
    """Return full org tree as nested JSON."""
    return jsonify({"org_chart": get_org_tree()})


@employees_bp.route("/stats/overview", methods=["GET"])
@jwt_required()
def stats_overview():
    """Aggregated stats for dashboard."""
    total = Employee.query.count()
    active = Employee.query.filter_by(employment_status="active").count()
    pending = Employee.query.filter_by(employment_status="pending_approval").count()
    on_leave = Employee.query.filter_by(employment_status="on_leave").count()

    return jsonify({
        "total": total,
        "active": active,
        "pending_approval": pending,
        "on_leave": on_leave,
    })
