import os
from flask import Flask, jsonify, render_template
from flask_cors import CORS

from config import Config
from models.db import db

# Import models
from models.user import User
from models.evidence import Evidence
from models.audit_log import AuditLog

# Import routes
from routes.evidence_routes import evidence_bp
from routes.logs_routes import logs_bp
from routes.auth_routes import auth_bp
from routes.admin_routes import admin_bp

def create_app():
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static"
    )
    app.config.from_object(Config)

    CORS(app)
    db.init_app(app)

    # Ensure folders exist
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(os.path.join(os.path.dirname(__file__), "database"), exist_ok=True)

    with app.app_context():
        db.create_all()

    # Register blueprints
    app.register_blueprint(evidence_bp)
    app.register_blueprint(logs_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    @app.route("/")
    def home():
        return render_template("login.html")

    @app.route("/login")
    def login_page():
        return render_template("login.html")

    @app.route("/register")
    def register_page():
        return render_template("register.html")

    @app.route("/dashboard")
    def dashboard_page():
        return render_template("dashboard.html")

    @app.route("/upload")
    def upload_page():
        return render_template("upload-evidence.html")

    @app.route("/evidence")
    def evidence_list_page():
        return render_template("evidence-list.html")

    @app.route("/evidence-details")
    def evidence_details_page():
        return render_template("evidence-details.html")

    @app.route("/verify")
    def verify_page():
        return render_template("verify-integrity.html")

    @app.route("/logs")
    def logs_page():
        return render_template("logs.html")

    @app.route("/admin")
    def admin_page():
        return render_template("admin.html")

    print(app.url_map)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)