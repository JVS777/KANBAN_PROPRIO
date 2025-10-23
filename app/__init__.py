from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# Global SQLAlchemy instance
# Initialized in create_app

db = SQLAlchemy()


def create_app() -> Flask:
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object("app.config.Config")

    # Initialize extensions
    db.init_app(app)

    # Register blueprints
    with app.app_context():
        # Import models to ensure table metadata is registered
        from app import models  # noqa: F401

        # Create database tables if they don't exist
        db.create_all()

        # Register admin blueprint
        from app.admin.routes import admin_bp
        app.register_blueprint(admin_bp, url_prefix="/admin")

    return app
