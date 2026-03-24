from views.generated.core_area_views import (
    AREA_CORE_BLUEPRINTS,
    area_bp,
    area_types_bp,
    svc_area,
    svc_area_types,
)
from views.generated.core_budget_views import (
    BUDGET_CORE_BLUEPRINTS,
    budget_archive_bp,
    budget_bp,
    budget_item_bp,
    svc_budget,
    svc_budget_archive,
    svc_budget_item,
)
from views.generated.core_platform_views import (
    PLATFORM_CORE_BLUEPRINTS,
    auth_tokens_bp,
    cache_bp,
    calendar_bp,
    calendar_types_bp,
    color_bp,
    svc_auth_tokens,
    svc_cache,
    svc_calendar,
    svc_calendar_types,
    svc_color,
)


CORE_GENERATED_BLUEPRINTS = AREA_CORE_BLUEPRINTS + BUDGET_CORE_BLUEPRINTS + PLATFORM_CORE_BLUEPRINTS
