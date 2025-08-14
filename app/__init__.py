
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()

def create_app():
    app = Flask(__name__)
    app.config.from_object("app.settings.Config")
    db.init_app(app)
    migrate.init_app(app, db)

    with app.app_context():
        from app import models  # noqa: F401
        from app.routes import bp as routes_bp
        app.register_blueprint(routes_bp)

        # Create tables if they don't exist (handy for local/dev)
        db.create_all()

    return app
