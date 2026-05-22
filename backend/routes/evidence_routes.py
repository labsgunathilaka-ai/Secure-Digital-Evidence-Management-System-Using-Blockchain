import os
import tempfile
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app, send_file, g

from models.db import db
from models.evidence import Evidence
from models.audit_log import AuditLog
from services.hash_service import generate_sha256
from services.crypto_service import encrypt_file_data, decrypt_file_data
from utils.decorators import token_required, roles_required

evidence_bp = Blueprint("evidence_bp", __name__)


def generate_evidence_id():
    now = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"EV{now}"


@evidence_bp.route("/api/evidence/upload", methods=["POST"])
@token_required
@roles_required("admin", "investigator")
def upload_evidence():
    try:
        file = request.files.get("file")
        case_id = request.form.get("caseId")
        title = request.form.get("title")
        description = request.form.get("description")
        evidence_type = request.form.get("evidenceType")
        collected_date = request.form.get("collectedDate")
        uploaded_by = g.current_user.id

        if not file:
            return jsonify({"error": "No file uploaded"}), 400

        if not case_id or not title or not evidence_type:
            return jsonify({"error": "Missing required fields"}), 400

        file_bytes = file.read()

        # Generate SHA-256 hash
        sha256_hash = generate_sha256(file_bytes)

        # Encrypt file data
        encryption_key = os.getenv(
            "ENCRYPTION_KEY",
            "12345678901234567890123456789012"
        ).encode()

        encrypted_data = encrypt_file_data(file_bytes, encryption_key)

        # Build encrypted filename/path
        evidence_id = generate_evidence_id()
        original_filename = file.filename
        ext = os.path.splitext(original_filename)[1]
        encrypted_filename = f"{evidence_id}{ext}.enc"
        encrypted_path = os.path.join(
            current_app.config["UPLOAD_FOLDER"],
            encrypted_filename
        )

        # Save encrypted file
        with open(encrypted_path, "wb") as f:
            f.write(encrypted_data)

        # Save evidence record
        evidence = Evidence(
            evidence_id=evidence_id,
            case_id=case_id,
            title=title,
            description=description,
            file_name=original_filename,
            file_type=evidence_type,
            encrypted_file_path=encrypted_path,
            sha256_hash=sha256_hash,
            status="Pending",
            collected_date=collected_date,
            uploaded_by=uploaded_by
        )
        db.session.add(evidence)
        db.session.commit()

        # Save audit log
        log = AuditLog(
            evidence_id_ref=evidence.id,
            user_id=uploaded_by,
            action="UPLOAD",
            note=f"Evidence {evidence_id} uploaded and encrypted successfully"
        )
        db.session.add(log)
        db.session.commit()

        return jsonify({
            "message": "Evidence uploaded successfully",
            "evidence_id": evidence_id,
            "sha256_hash": sha256_hash,
            "encrypted_file_path": encrypted_path
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@evidence_bp.route("/api/evidence/list", methods=["GET"])
@token_required
def list_evidence():
    try:
        evidences = Evidence.query.order_by(Evidence.created_at.desc()).all()

        results = []
        for e in evidences:
            results.append({
                "id": e.id,
                "evidence_id": e.evidence_id,
                "case_id": e.case_id,
                "title": e.title,
                "description": e.description,
                "file_name": e.file_name,
                "file_type": e.file_type,
                "encrypted_file_path": e.encrypted_file_path,
                "sha256_hash": e.sha256_hash,
                "status": e.status,
                "collected_date": e.collected_date,
                "uploaded_by": e.uploaded_by,
                "created_at": e.created_at.strftime("%Y-%m-%d %H:%M:%S") if e.created_at else None
            })

        return jsonify(results), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@evidence_bp.route("/api/evidence/<string:evidence_id>", methods=["GET"])
@token_required
def get_evidence_details(evidence_id):
    try:
        evidence = Evidence.query.filter_by(evidence_id=evidence_id).first()

        if not evidence:
            return jsonify({"error": "Evidence not found"}), 404

        return jsonify({
            "id": evidence.id,
            "evidence_id": evidence.evidence_id,
            "case_id": evidence.case_id,
            "title": evidence.title,
            "description": evidence.description,
            "file_name": evidence.file_name,
            "file_type": evidence.file_type,
            "encrypted_file_path": evidence.encrypted_file_path,
            "sha256_hash": evidence.sha256_hash,
            "status": evidence.status,
            "collected_date": evidence.collected_date,
            "uploaded_by": evidence.uploaded_by,
            "created_at": evidence.created_at.strftime("%Y-%m-%d %H:%M:%S") if evidence.created_at else None
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@evidence_bp.route("/api/evidence/verify/<string:evidence_id>", methods=["POST"])
@token_required
@roles_required("admin", "auditor", "investigator")
def verify_evidence(evidence_id):
    try:
        evidence = Evidence.query.filter_by(evidence_id=evidence_id).first()

        if not evidence:
            return jsonify({"error": "Evidence not found"}), 404

        file_path = evidence.encrypted_file_path

        if not os.path.exists(file_path):
            return jsonify({"error": "Encrypted file missing"}), 404

        with open(file_path, "rb") as f:
            encrypted_data = f.read()

        encryption_key = os.getenv(
            "ENCRYPTION_KEY",
            "12345678901234567890123456789012"
        ).encode()

        decrypted_data = decrypt_file_data(encrypted_data, encryption_key)
        recalculated_hash = generate_sha256(decrypted_data)

        if recalculated_hash == evidence.sha256_hash:
            evidence.status = "Verified"
            result = "Integrity Verified"
        else:
            evidence.status = "Tampered"
            result = "Evidence Tampered"

        db.session.commit()

        log = AuditLog(
            evidence_id_ref=evidence.id,
            user_id=g.current_user.id,
            action="VERIFY",
            note=result
        )
        db.session.add(log)
        db.session.commit()

        return jsonify({
            "result": result,
            "stored_hash": evidence.sha256_hash,
            "calculated_hash": recalculated_hash
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@evidence_bp.route("/api/evidence/download/<string:evidence_id>", methods=["GET"])
@token_required
@roles_required("admin", "investigator", "auditor")
def download_evidence(evidence_id):
    try:
        evidence = Evidence.query.filter_by(evidence_id=evidence_id).first()

        if not evidence:
            return jsonify({"error": "Evidence not found"}), 404

        file_path = evidence.encrypted_file_path

        if not os.path.exists(file_path):
            return jsonify({"error": "Encrypted file missing"}), 404

        # Read encrypted file
        with open(file_path, "rb") as f:
            encrypted_data = f.read()

        encryption_key = os.getenv(
            "ENCRYPTION_KEY",
            "12345678901234567890123456789012"
        ).encode()

        # Decrypt data
        decrypted_data = decrypt_file_data(encrypted_data, encryption_key)

        # Save to a temporary file for download response
        original_filename = evidence.file_name
        suffix = os.path.splitext(original_filename)[1] or ".bin"

        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        temp_file.write(decrypted_data)
        temp_file.close()

        # Save audit log
        log = AuditLog(
            evidence_id_ref=evidence.id,
            user_id=g.current_user.id,
            action="DOWNLOAD",
            note=f"Evidence {evidence.evidence_id} downloaded successfully"
        )
        db.session.add(log)
        db.session.commit()

        return send_file(
            temp_file.name,
            as_attachment=True,
            download_name=original_filename
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500