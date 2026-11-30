from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

projects_bp = Blueprint("projects", __name__)


@projects_bp.route("", methods=["GET"])
@jwt_required()
def list_projects():
    return jsonify({"projects": [], "message": "Projects module — coming in Phase 4"})
