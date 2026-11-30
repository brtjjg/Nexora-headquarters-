from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

finance_bp = Blueprint("finance", __name__)


@finance_bp.route("/summary", methods=["GET"])
@jwt_required()
def summary():
    return jsonify({
        "summary": {"revenue": 0, "expenses": 0, "profit": 0},
        "message": "Finance module — coming in Phase 4",
    })
