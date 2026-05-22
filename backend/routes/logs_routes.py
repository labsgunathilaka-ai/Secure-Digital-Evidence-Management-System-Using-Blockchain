from flask import Blueprint, jsonify
from models.audit_log import AuditLog
from utils.decorators import token_required, roles_required

logs_bp = Blueprint("logs_bp", __name__)


@logs_bp.route("/api/logs", methods=["GET"])
@token_required
@roles_required("admin", "auditor")
def get_logs():
    try:
        logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).all()

        results = []
        for log in logs:
            results.append({
                "id": log.id,
                "evidence_id_ref": log.evidence_id_ref,
                "user_id": log.user_id,
                "action": log.action,
                "note": log.note,
                "timestamp": log.timestamp.strftime("%Y-%m-%d %H:%M:%S") if log.timestamp else None
            })

        return jsonify(results), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500