from views.generated.domain_commercial_cost_views import (
    COMMERCIAL_COST_BLUEPRINTS,
    cost_estimate_bp,
    cost_estimate_item_bp,
)
from views.generated.domain_commercial_customer_views import (
    COMMERCIAL_CUSTOMER_BLUEPRINTS,
    customer_businesses_bp,
    customer_types_bp,
    customers_bp,
)


COMMERCIAL_DOMAIN_BLUEPRINTS = COMMERCIAL_COST_BLUEPRINTS + COMMERCIAL_CUSTOMER_BLUEPRINTS
