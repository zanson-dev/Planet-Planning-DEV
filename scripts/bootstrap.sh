#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

VENV_DIR="${VENV_DIR:-$REPO_ROOT/.venv}"
if [ -f "$VENV_DIR/Scripts/python.exe" ]; then
  VENV_PY="$VENV_DIR/Scripts/python.exe"
else
  VENV_PY="$VENV_DIR/bin/python"
fi

echo "==> Installing project runtime"
bash "$REPO_ROOT/shell/install.sh"

if [ ! -x "$VENV_PY" ]; then
  echo "Virtualenv python not found at $VENV_PY" >&2
  exit 1
fi

echo "==> Running smokecheck"
if ! "$VENV_PY" "$REPO_ROOT/scripts/smokecheck.py"; then
  echo "Smokecheck failed. Inspect the local DB with:"
  echo "  $VENV_PY $REPO_ROOT/scripts/db_repair.py status"
  echo "If SQLite is stuck in disk I/O error, rebuild it with:"
  echo "  $VENV_PY $REPO_ROOT/scripts/db_repair.py rebuild --yes"
  exit 1
fi

echo "==> Running mobile companion check"
"$VENV_PY" "$REPO_ROOT/scripts/mobile_companion_check.py"

echo "==> Running baseline tests"
"$VENV_PY" -m pytest \
  "$REPO_ROOT/tests/test_mobile_companion_support.py" \
  "$REPO_ROOT/tests/test_ppp_pal.py" \
  "$REPO_ROOT/tests/test_feature_flags.py" \
  "$REPO_ROOT/tests/test_app_integration.py" \
  "$REPO_ROOT/tests/test_security_baseline.py" \
  "$REPO_ROOT/tests/test_security_authorization.py" \
  "$REPO_ROOT/tests/test_invoice_route_security.py" \
  "$REPO_ROOT/tests/test_input_validation.py" \
  "$REPO_ROOT/tests/test_auth_routes.py" \
  "$REPO_ROOT/tests/test_dashboard_api_security.py" \
  "$REPO_ROOT/tests/test_hr_api_routes.py" \
  "$REPO_ROOT/tests/test_team_and_task_routes.py" \
  "$REPO_ROOT/tests/test_generated_crud_routes.py" \
  "$REPO_ROOT/tests/test_legacy_routes.py" \
  "$REPO_ROOT/tests/test_launcher_status.py" \
  "$REPO_ROOT/tests/test_db_repair.py" \
  "$REPO_ROOT/tests/test_empty_states.py" \
  "$REPO_ROOT/tests/test_smokecheck.py" \
  "$REPO_ROOT/tests/test_demo_auth_flow.py" \
  "$REPO_ROOT/tests/test_demo_client_flow.py" \
  "$REPO_ROOT/tests/test_demo_dashboard_flow.py" \
  "$REPO_ROOT/tests/test_demo_hr_flow.py" \
  "$REPO_ROOT/tests/test_demo_invoice_flow.py" \
  "$REPO_ROOT/tests/test_demo_budget_flow.py" \
  "$REPO_ROOT/tests/test_demo_cost_estimate_flow.py" \
  "$REPO_ROOT/tests/test_demo_cost_category_mapping_flow.py" \
  "$REPO_ROOT/tests/test_demo_economy_mapping_flow.py" \
  "$REPO_ROOT/tests/test_demo_incoming_invoice_flow.py" \
  "$REPO_ROOT/tests/test_demo_incoming_approval_flow.py" \
  "$REPO_ROOT/tests/test_demo_pricing_flow.py" \
  "$REPO_ROOT/tests/test_demo_project_ops_flow.py" \
  "$REPO_ROOT/tests/test_project_mutation_routes.py" \
  "$REPO_ROOT/tests/test_demo_schedule_flow.py" \
  "$REPO_ROOT/tests/test_demo_support_views.py" \
<<<<<<< Updated upstream
  "$REPO_ROOT/tests/test_admin_routes.py" \
  "$REPO_ROOT/tests/test_system_and_settings_routes.py"
=======
  "$REPO_ROOT/tests/test_employees.py" \
  "$REPO_ROOT/tests/test_leave.py" \
  "$REPO_ROOT/tests/test_rbac.py"
>>>>>>> Stashed changes

echo "Bootstrap complete"
