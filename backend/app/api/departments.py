from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models.department import Department
from app.utils.decorators import role_required, get_current_user
from app.services.audit_service import log_action

departments_bp = Blueprint("departments", __name__)


@departments_bp.route("", methods=["GET"])
@jwt_required()
def list_departments():
    flat = request.args.get("flat") == "true"

    if flat:
        depts = Department.query.filter_by(is_active=True).order_by(
            Department.display_order, Department.name
        ).all()
        return jsonify({"departments": [d.to_dict() for d in depts]})

    # Return tree: only roots (no parent)
    roots = Department.query.filter_by(
        is_active=True, parent_department_id=None
    ).order_by(Department.display_order, Department.name).all()

    return jsonify({"departments": [d.to_dict(include_children=True) for d in roots]})


@departments_bp.route("/<department_id>", methods=["GET"])
@jwt_required()
def get_department(department_id):
    dept = Department.query.get(department_id)
    if not dept:
        return jsonify({"error": "not_found"}), 404
    return jsonify({"department": dept.to_dict(include_children=True)})


@departments_bp.route("", methods=["POST"])
@jwt_required()
@role_required("ceo", "admin", "executive")
def create_department():
    data = request.get_json() or {}
    user = get_current_user()

    if not data.get("name"):
        return jsonify({"error": "validation", "message": "name required"}), 400

    if data.get("code"):
        if Department.query.filter_by(code=data["code"]).first():
            return jsonify({"error": "conflict", "message": "Code already in use"}), 409

    dept = Department(
        name=data["name"],
        code=data.get("code"),
        description=data.get("description"),
        parent_department_id=data.get("parent_department_id"),
        head_employee_id=data.get("head_employee_id"),
        cost_center=data.get("cost_center"),
        budget_amount=data.get("budget_amount"),
        budget_currency=data.get("budget_currency", "KES"),
        display_order=data.get("display_order", 0),
    )
    db.session.add(dept)
    db.session.commit()

    log_action(user.id, "create", "department", dept.id, new_values=dept.to_dict())
    return jsonify({"department": dept.to_dict()}), 201


@departments_bp.route("/<department_id>", methods=["PUT"])
@jwt_required()
@role_required("ceo", "admin", "executive")
def update_department(department_id):
    dept = Department.query.get(department_id)
    if not dept:
        return jsonify({"error": "not_found"}), 404

    user = get_current_user()
    data = request.get_json() or {}

    old_values = {}
    for field in ("name", "code", "description", "parent_department_id",
                  "head_employee_id", "cost_center", "budget_amount",
                  "budget_currency", "is_active", "display_order"):
        if field in data:
            old_values[field] = str(getattr(dept, field, ""))
            setattr(dept, field, data[field])

    db.session.commit()
    log_action(user.id, "update", "department", dept.id,
               old_values=old_values, new_values=data)
    return jsonify({"department": dept.to_dict(include_children=True)})


@departments_bp.route("/<department_id>", methods=["DELETE"])
@jwt_required()
@role_required("ceo", "admin")
def delete_department(department_id):
    dept = Department.query.get(department_id)
    if not dept:
        return jsonify({"error": "not_found"}), 404

    if dept.employees:
        return jsonify({
            "error": "has_employees",
            "message": f"Cannot delete: {len(dept.employees)} employees still assigned",
        }), 400

    if dept.children:
        return jsonify({
            "error": "has_children",
            "message": "Cannot delete: sub-departments exist",
        }), 400

    user = get_current_user()
    old = dept.to_dict()
    db.session.delete(dept)
    db.session.commit()
    log_action(user.id, "delete", "department", department_id, old_values=old)
    return jsonify({"message": "Deleted"})
