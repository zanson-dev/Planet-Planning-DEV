from scaffold.blueprint_registry import register_all_blueprints
from scaffold.shell_routes import register_shell_routes


def register_blueprints(app):
    register_all_blueprints(app)
    register_shell_routes(app)
<<<<<<< Updated upstream
=======
    
>>>>>>> Stashed changes
