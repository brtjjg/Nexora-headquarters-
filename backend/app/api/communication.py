from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

communication_bp = Blueprint("communication", __name__)


@communication_bp.route("/channels", methods=["GET"])
@jwt_required()
def list_channels():
    return jsonify({"channels": [], "message": "Nexora Connect — coming in Phase 3"})
