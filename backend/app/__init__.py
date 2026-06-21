from flask import Flask
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from app.config import Config
from app.extensions import cors, db, migrate
from app.routes import admin_bp, customer_bp, docs_bp
from app.services.exceptions import AppError
from app.utils.responses import error


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(
        app,
        resources={
            r"/api/*": {
                "origins": app.config["CORS_ORIGINS"]
            }
        },
    )

    app.register_blueprint(customer_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(docs_bp)

    @app.errorhandler(ValidationError)
    def handle_marshmallow(exc):
        return error("Validation failed.", 422, exc.messages)

    @app.errorhandler(AppError)
    def handle_app_error(exc):
        return error(exc.message, exc.status_code)

    @app.errorhandler(IntegrityError)
    def handle_integrity(exc):
        db.session.rollback()
        return error("Database constraint failed.", 409, str(exc.orig))

    @app.errorhandler(404)
    def handle_404(exc):
        return error("Route not found.", 404)

    @app.errorhandler(Exception)
    def handle_exception(exc):
        db.session.rollback()
        if app.config.get("TESTING"):
            raise exc
        return error("Unexpected server error.", 500)

    return app
