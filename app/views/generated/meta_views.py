from views.generated.meta_access_views import (
    ACCESS_META_BLUEPRINTS,
    permission_bp,
    permission_group_bp,
    role_bp,
    role_permission_map_bp,
    role_permissions_bp,
)
from views.generated.meta_identity_views import (
    IDENTITY_META_BLUEPRINTS,
    team_api_bp,
    user_bp,
    user_role_map_bp,
)
from views.generated.meta_project_views import (
    PROJECT_META_BLUEPRINTS,
    priority_list_bp,
    project_api_bp,
    project_archive_bp,
    project_status_bp,
    project_type_bp,
)


META_GENERATED_BLUEPRINTS = PROJECT_META_BLUEPRINTS + ACCESS_META_BLUEPRINTS + IDENTITY_META_BLUEPRINTS
