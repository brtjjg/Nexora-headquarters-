from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

meetings_bp = Blueprint("meetings", __name__)


@meetings_bp.route("", methods=["GET"])
@jwt_required()
def list_meetings():
    return jsonify({"meetings": [], "message": "Meetings module — coming in Phase 3"})
