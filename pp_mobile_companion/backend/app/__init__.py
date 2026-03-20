from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager

from .config import Config


db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    from .api.mobile.auth import auth_bp
    from .api.mobile.dashboard import dashboard_bp
    from .api.mobile.work_orders import work_orders_bp
    from .api.mobile.time_entries import time_entries_bp
    from .api.mobile.diary import diary_bp
    from .api.mobile.trips import trips_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(work_orders_bp)
    app.register_blueprint(time_entries_bp)
    app.register_blueprint(diary_bp)
    app.register_blueprint(trips_bp)

    @app.get('/health')
    def health():
        return {
            'status': 'ok',
            'auth_mode': app.config.get('MOBILE_AUTH_MODE', 'demo'),
            'main_app_auth_bridge': app.config.get('MAIN_APP_AUTH_BRIDGE', 'planned'),
        }

    return app
