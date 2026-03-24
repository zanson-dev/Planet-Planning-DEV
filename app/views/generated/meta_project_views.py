from views.generated.meta_project_catalog_views import (
    PROJECT_CATALOG_META_BLUEPRINTS,
    priority_list_bp,
    project_archive_bp,
    project_status_bp,
    project_type_bp,
)
from views.generated.meta_project_entity_views import (
    PROJECT_ENTITY_META_BLUEPRINTS,
    project_api_bp,
)


PROJECT_META_BLUEPRINTS = PROJECT_ENTITY_META_BLUEPRINTS + PROJECT_CATALOG_META_BLUEPRINTS
