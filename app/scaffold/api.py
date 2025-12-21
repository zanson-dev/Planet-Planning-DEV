from flask import jsonify
from .navigation import get_filtered_navigation

def register_scaffold_api(app):

    @app.get("/config/navigation")
    def config_navigation():
        return jsonify(get_filtered_navigation())
