from datetime import date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models.office import Office
from app.utils.decorators import role_required, get_current_user
from app.services.audit_service import log_action

offices_bp = Blueprint("offices", __name__)


@offices_bp.route("", methods=["GET"])
@jwt_required()
def list_offices():
    offices = Office.query.filter_by(is_active=True).order_by(Office.name).all()
    return jsonify({"offices": [o.to_dict() for o in offices]})


@offices_bp.route("/<office_id>", methods=["GET"])
@jwt_required()
def get_office(office_id):
    office = Office.query.get(office_id)
    if not office:
        return jsonify({"error": "not_found"}), 404

    employees = [e.to_dict_minimal() for e in office.employees if e.employment_status == "active"]
    return jsonify({
        "office": office.to_dict(),
        "employees": employees,
    })


@offices_bp.route("", methods=["POST"])
@jwt_required()
@role_required("ceo", "admin", "executive")
def create_office():
    data = request.get_json() or {}
    user = get_current_user()

    if not data.get("name") or not data.get("country"):
        return jsonify({"error": "validation", "message": "name and country required"}), 400

    office = Office(
        name=data["name"],
        office_type=data.get("office_type", "branch"),
        country=data["country"],
        city=data.get("city"),
        address=data.get("address"),
        postal_code=data.get("postal_code"),
        timezone=data.get("timezone", "Africa/Nairobi"),
        phone=data.get("phone"),
        email=data.get("email"),
        manager_employee_id=data.get("manager_employee_id"),
        opened_date=date.fromisoformat(data["opened_date"]) if data.get("opened_date") else None,
    )
    db.session.add(office)
    db.session.commit()

    log_action(user.id, "create", "office", office.id, new_values=office.to_dict())
    return jsonify({"office": office.to_dict()}), 201


@offices_bp.route("/<office_id>", methods=["PUT"])
@jwt_required()
@role_required("ceo", "admin", "executive")
def update_office(office_id):
    office = Office.query.get(office_id)
    if not office:
        return jsonify({"error": "not_found"}), 404

    user = get_current_user()
    data = request.get_json() or {}

    old = office.to_dict()
    for field in ("name", "office_type", "country", "city", "address",
                  "postal_code", "timezone", "phone", "email",
                  "manager_employee_id", "is_active"):
        if field in data:
            setattr(office, field, data[field])

    if "opened_date" in data:
        office.opened_date = date.fromisoformat(data["opened_date"]) if data["opened_date"] else None

    db.session.commit()
    log_action(user.id, "update", "office", office.id,
               old_values=old, new_values=data)
    return jsonify({"office": office.to_dict()})
