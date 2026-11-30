from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

contracts_bp = Blueprint("contracts", __name__)


@contracts_bp.route("", methods=["GET"])
@jwt_required()
def list_contracts():
    return jsonify({"contracts": [], "message": "Contracts module — coming in Phase 4"})
