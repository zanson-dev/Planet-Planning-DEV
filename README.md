# Kalkyl

## HR System

### Start
- Install dependencies: `pip install -r requirements.txt`
- Run migrations: `python3 app/database/migrations/migrate.py`
- Start app: `bash App.sh --start`

### HR Routes
- Dashboard: `/hr`
- Employees: `/hr/employees`
- Leave: `/hr/leave`
- Time: `/hr/time`
- Documents: `/hr/documents`
- Cases: `/hr/cases`
- Onboarding: `/hr/onboarding`
- Audit: `/hr/audit`

### HR API
- `GET/POST /api/hr/employees`
- `PUT/DELETE /api/hr/employees/<id>`
- `GET/POST /api/hr/leave`
- `PUT/DELETE /api/hr/leave/<id>`
- `GET/POST /api/hr/time`
- `PUT/DELETE /api/hr/time/<id>`
- `GET/POST /api/hr/documents`
- `PUT/DELETE /api/hr/documents/<id>`
- `GET/POST /api/hr/cases`
- `PUT/DELETE /api/hr/cases/<id>`
- `GET/POST /api/hr/onboarding`
- `GET /api/hr/audit`

### Legacy Compatibility
- HR legacy routes redirect to the new module:
  - `/hr_management/employees` -> `/hr/employees`
  - `/hr_management/departments` -> `/hr/employees`
  - `/hr_management/attendance` -> `/hr/time`
- Admin role/permission endpoints remain under `/admin/*` and still use the existing tables.

### Permissions
- Existing role/permission tables are reused: `role`, `permission`, `permission_group`, `role_permission_map`, `user_role_map`.
- Use `/admin/roles` and `/admin/perms` to manage them.

### Testing
- Run tests: `pytest`

