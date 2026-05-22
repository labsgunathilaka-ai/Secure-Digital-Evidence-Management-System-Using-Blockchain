from datetime import datetime
from models.db import db


class Evidence(db.Model):
    __tablename__ = "evidence"

    id = db.Column(db.Integer, primary_key=True)
    evidence_id = db.Column(db.String(50), unique=True, nullable=False)
    case_id = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    file_name = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(100), nullable=False)
    encrypted_file_path = db.Column(db.String(300), nullable=False)
    sha256_hash = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(50), default="Pending")
    collected_date = db.Column(db.String(50), nullable=True)
    uploaded_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    logs = db.relationship("AuditLog", backref="evidence", lazy=True)

    def __repr__(self):
        return f"<Evidence {self.evidence_id}>"