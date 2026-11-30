from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models.platform import Platform
from app.utils.decorators import role_required, get_current_user
from app.services.audit_service import log_action

platforms_bp = Blueprint("platforms", __name__)


@platforms_bp.route("", methods=["GET"])
@jwt_required()
def list_platforms():
    platforms = Platform.query.order_by(Platform.name).all()
    return jsonify({"platforms": [p.to_dict() for p in platforms]})


@platforms_bp.route("", methods=["POST"])
@jwt_required()
@role_required("ceo", "admin")
def create_platform():
    data = request.get_json() or {}
    if not data.get("name") or not data.get("slug"):
        return jsonify({"error": "validation"}), 400

    if Platform.query.filter_by(slug=data["slug"]).first():
        return jsonify({"error": "conflict", "message": "Slug already exists"}), 409

    user = get_current_user()
    platform = Platform(
        name=data["name"],
        slug=data["slug"],
        description=data.get("description"),
        platform_type=data.get("platform_type"),
        status=data.get("status", "active"),
        api_base_url=data.get("api_base_url"),
        logo_url=data.get("logo_url"),
    )
    db.session.add(platform)
    db.session.commit()
    log_action(user.id, "create", "platform", platform.id, new_values=platform.to_dict())
    return jsonify({"platform": platform.to_dict()}), 201


@platforms_bp.route("/<slug>", methods=["GET"])
@jwt_required()
def get_platform(slug):
    platform = Platform.query.filter_by(slug=slug).first()
    if not platform:
        return jsonify({"error": "not_found"}), 404
    return jsonify({"platform": platform.to_dict()})
