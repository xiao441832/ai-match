from flask import Flask

from app.config import Config
from app.extensions import cors, db, migrate


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db, render_as_batch=True)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config["ALLOWED_ORIGINS"] or "*"}},
    )

    from app.routes.tryon_routes import tryon_bp
    from app.routes.wardrobe_routes import wardrobe_bp

    app.register_blueprint(tryon_bp, url_prefix="/api")
    app.register_blueprint(wardrobe_bp, url_prefix="/api")
    return app
