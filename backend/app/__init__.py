from flask import Flask, jsonify
from app.config import Config
from app.extensions import db, migrate, jwt, cors


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    # ─── Live modules ────────────────────────────────────────────────
    from app.api.auth import auth_bp
    from app.api.company import company_bp
    from app.api.documents import documents_bp
    from app.api.uploads import uploads_bp
    from app.api.employees import employees_bp
    from app.api.departments import departments_bp
    from app.api.offices import offices_bp
    from app.api.platforms import platforms_bp
    from app.api.dashboard import dashboard_bp

    # ─── Scaffolded modules (stubs) ──────────────────────────────────
    from app.api.communication import communication_bp
    from app.api.meetings import meetings_bp
    from app.api.finance import finance_bp
    from app.api.contracts import contracts_bp
    from app.api.projects import projects_bp

    app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")
    app.register_blueprint(company_bp, url_prefix="/api/v1/company")
    app.register_blueprint(documents_bp, url_prefix="/api/v1/documents")
    app.register_blueprint(uploads_bp, url_prefix="/api/v1/uploads")
    app.register_blueprint(employees_bp, url_prefix="/api/v1/employees")
    app.register_blueprint(departments_bp, url_prefix="/api/v1/departments")
    app.register_blueprint(offices_bp, url_prefix="/api/v1/offices")
    app.register_blueprint(platforms_bp, url_prefix="/api/v1/platforms")
    app.register_blueprint(dashboard_bp, url_prefix="/api/v1/dashboard")
    app.register_blueprint(communication_bp, url_prefix="/api/v1/communication")
    app.register_blueprint(meetings_bp, url_prefix="/api/v1/meetings")
    app.register_blueprint(finance_bp, url_prefix="/api/v1/finance")
    app.register_blueprint(contracts_bp, url_prefix="/api/v1/contracts")
    app.register_blueprint(projects_bp, url_prefix="/api/v1/projects")

    @app.route("/api/v1/health")
    def health():
        return jsonify({"status": "ok", "service": "nexora-hq", "version": "0.2.0"}), 200

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "not_found"}), 404

    @app.errorhandler(413)
    def too_large(e):
        return jsonify({"error": "file_too_large"}), 413

    return app
