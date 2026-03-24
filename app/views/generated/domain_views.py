from views.generated.domain_commercial_views import (
    COMMERCIAL_DOMAIN_BLUEPRINTS,
    cost_estimate_bp,
    cost_estimate_item_bp,
    customer_businesses_bp,
    customer_types_bp,
    customers_bp,
)
from views.generated.domain_operational_views import (
    OPERATIONAL_DOMAIN_BLUEPRINTS,
    issue_item_bp,
    issues_bp,
    schematics_bp,
    site_bp,
    site_types_bp,
)


DOMAIN_GENERATED_BLUEPRINTS = COMMERCIAL_DOMAIN_BLUEPRINTS + OPERATIONAL_DOMAIN_BLUEPRINTS
