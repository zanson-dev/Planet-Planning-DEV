from views.generated.domain_operational_issue_views import (
    OPERATIONAL_ISSUE_BLUEPRINTS,
    issue_item_bp,
    issues_bp,
)
from views.generated.domain_operational_site_views import (
    OPERATIONAL_SITE_BLUEPRINTS,
    schematics_bp,
    site_bp,
    site_types_bp,
)


OPERATIONAL_DOMAIN_BLUEPRINTS = OPERATIONAL_ISSUE_BLUEPRINTS + OPERATIONAL_SITE_BLUEPRINTS
