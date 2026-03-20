from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from typing import Any


def _utcnow_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def ensure_accounting_schema(db: sqlite3.Connection):
    """
    Ensure accounting-related tables/columns exist.

    Note: we keep this in-code guard to be resilient even if the migration runner
    is misconfigured; production should still apply SQL migrations.
    """

    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS account (
            account_number TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            kind TEXT NOT NULL DEFAULT 'other',
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS invoice_account_settings (
            key TEXT PRIMARY KEY,
            value TEXT
        );

        CREATE TABLE IF NOT EXISTS project_account_map (
            project_id INTEGER PRIMARY KEY REFERENCES project(project_id) ON DELETE CASCADE,
            account_number TEXT REFERENCES account(account_number),
            updated_by INTEGER REFERENCES user(user_id),
            updated_at TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_project_account_map_account ON project_account_map(account_number);

        CREATE TABLE IF NOT EXISTS incoming_invoice_allocation (
            allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            incoming_id INTEGER NOT NULL REFERENCES incoming_invoice(incoming_id) ON DELETE CASCADE,
            project_id INTEGER REFERENCES project(project_id),
            cost_category_id INTEGER REFERENCES cost_category(category_id),
            account_number TEXT NOT NULL REFERENCES account(account_number),
            amount REAL,
            currency TEXT,
            note TEXT,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_by INTEGER REFERENCES user(user_id),
            created_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_incoming_alloc_invoice ON incoming_invoice_allocation(incoming_id);
        CREATE INDEX IF NOT EXISTS idx_incoming_alloc_active ON incoming_invoice_allocation(incoming_id, is_active);
        CREATE INDEX IF NOT EXISTS idx_incoming_alloc_cost_category ON incoming_invoice_allocation(cost_category_id);

        -- Cost estimate categories are created/seeded elsewhere in the app, but we keep a minimal
        -- guard here to avoid runtime errors in new environments.
        CREATE TABLE IF NOT EXISTS budget_category (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT
        );

        CREATE TABLE IF NOT EXISTS cost_category (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            budget_category_key TEXT
        );

        CREATE TABLE IF NOT EXISTS cost_category_account_map (
            cost_category_id INTEGER PRIMARY KEY REFERENCES cost_category(category_id) ON DELETE CASCADE,
            account_number TEXT REFERENCES account(account_number),
            updated_by INTEGER REFERENCES user(user_id),
            updated_at TEXT
        );
        """
    )

    alloc_cols = {r["name"] for r in db.execute("PRAGMA table_info(incoming_invoice_allocation)").fetchall()}
    if "cost_category_id" not in alloc_cols:
        db.execute("ALTER TABLE incoming_invoice_allocation ADD COLUMN cost_category_id INTEGER")
        db.execute("CREATE INDEX IF NOT EXISTS idx_incoming_alloc_cost_category ON incoming_invoice_allocation(cost_category_id)")

    cols = {r["name"] for r in db.execute("PRAGMA table_info(incoming_invoice)").fetchall()}
    if "approved_account_number" not in cols:
        db.execute("ALTER TABLE incoming_invoice ADD COLUMN approved_account_number TEXT")
    if "approved_project_id" not in cols:
        db.execute("ALTER TABLE incoming_invoice ADD COLUMN approved_project_id INTEGER")
    if "approved_at" not in cols:
        db.execute("ALTER TABLE incoming_invoice ADD COLUMN approved_at TEXT")
    if "approved_by" not in cols:
        db.execute("ALTER TABLE incoming_invoice ADD COLUMN approved_by INTEGER")
    if "approved_note" not in cols:
        db.execute("ALTER TABLE incoming_invoice ADD COLUMN approved_note TEXT")

    ce_cols = set()
    try:
        ce_cols = {r["name"] for r in db.execute("PRAGMA table_info(cost_estimate_item)").fetchall()}
    except Exception:
        ce_cols = set()
    if ce_cols and "account_number" not in ce_cols:
        db.execute("ALTER TABLE cost_estimate_item ADD COLUMN account_number TEXT")
        db.execute("CREATE INDEX IF NOT EXISTS idx_cost_estimate_item_account ON cost_estimate_item(account_number)")

    db.commit()


class AccountsStore:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        ensure_accounting_schema(self.db)

    def _max_numeric_project_account(self) -> int | None:
        """
        Returns the highest numeric account_number used for project accounts.

        Notes:
        - account_number is stored as TEXT; we only consider values that are all digits.
        - We consider both the `account` table (kind='project') and existing mappings
          in `project_account_map` (manual mappings may exist without an `account` row).
        """

        row = self.db.execute(
            """
            SELECT MAX(CAST(TRIM(account_number) AS INTEGER)) AS mx
              FROM account
             WHERE kind='project'
               AND account_number IS NOT NULL
               AND TRIM(account_number) <> ''
               AND TRIM(account_number) NOT GLOB '*[^0-9]*'
            """
        ).fetchone()
        mx1 = int(row["mx"]) if row and row["mx"] is not None else None

        row = self.db.execute(
            """
            SELECT MAX(CAST(TRIM(account_number) AS INTEGER)) AS mx
              FROM project_account_map
             WHERE account_number IS NOT NULL
               AND TRIM(account_number) <> ''
               AND TRIM(account_number) NOT GLOB '*[^0-9]*'
            """
        ).fetchone()
        mx2 = int(row["mx"]) if row and row["mx"] is not None else None

        if mx1 is None and mx2 is None:
            return None
        if mx1 is None:
            return mx2
        if mx2 is None:
            return mx1
        return max(mx1, mx2)

    def ensure_project_account(
        self,
        project_id: int,
        *,
        project_name: str | None = None,
        updated_by: int | None = None,
        start_at: int = 5000,
    ) -> dict[str, Any]:
        """
        Ensures a project has a mapped project account number.

        Behavior:
        - If the project already has a mapping, it is kept as-is (manual overrides win).
        - If missing, allocate the next sequential numeric account_number and create:
            - `account` row with kind='project'
            - `project_account_map` row mapping project_id -> account_number
        """

        existing = self.get_project_account(int(project_id))
        if existing:
            return {"status": "existing", "account_number": existing}

        # Use an explicit transaction lock to avoid duplicate allocations in concurrent requests.
        try:
            self.db.execute("BEGIN IMMEDIATE")

            existing = self.get_project_account(int(project_id))
            if existing:
                self.db.commit()
                return {"status": "existing", "account_number": existing}

            base = int(start_at) if int(start_at) > 0 else 5000
            mx = self._max_numeric_project_account()
            next_num = base if mx is None or mx < base else int(mx) + 1

            # Ensure we do not collide with any existing account numbers (any kind).
            while True:
                candidate = str(next_num)
                row = self.db.execute(
                    "SELECT 1 FROM account WHERE TRIM(CAST(account_number AS TEXT))=?",
                    (candidate,),
                ).fetchone()
                if not row:
                    break
                next_num += 1

            account_number = str(next_num)
            now = _utcnow_iso()
            safe_name = (project_name or f"Project {project_id}").strip() or f"Project {project_id}"
            account_name = f"Project account {account_number} - {safe_name}"

            self.db.execute(
                """
                INSERT INTO account (account_number, name, kind, is_active, created_at, updated_at)
                VALUES (?, ?, 'project', 1, ?, ?)
                ON CONFLICT(account_number) DO UPDATE SET
                  name=excluded.name,
                  kind=excluded.kind,
                  is_active=excluded.is_active,
                  updated_at=excluded.updated_at
                """,
                (account_number, account_name, now, now),
            )

            self.db.execute(
                """
                INSERT INTO project_account_map (project_id, account_number, updated_by, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(project_id) DO UPDATE SET
                  account_number=excluded.account_number,
                  updated_by=excluded.updated_by,
                  updated_at=excluded.updated_at
                """,
                (int(project_id), account_number, updated_by, now),
            )

            self.db.commit()
            return {"status": "created", "account_number": account_number}
        except Exception:
            try:
                self.db.rollback()
            except Exception:
                pass
            raise

    def list_accounts(self, *, active_only: bool = True) -> list[dict[str, Any]]:
        sql = "SELECT * FROM account"
        params: list[Any] = []
        if active_only:
            sql += " WHERE is_active=1"
        sql += " ORDER BY account_number"
        rows = self.db.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def upsert(self, *, account_number: str, name: str, kind: str, is_active: int = 1):
        now = _utcnow_iso()
        self.db.execute(
            """
            INSERT INTO account (account_number, name, kind, is_active, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(account_number) DO UPDATE SET
              name=excluded.name,
              kind=excluded.kind,
              is_active=excluded.is_active,
              updated_at=excluded.updated_at
            """,
            (account_number, name, kind, int(is_active), now, now),
        )
        self.db.commit()

    def set_active(self, account_number: str, *, is_active: bool):
        now = _utcnow_iso()
        self.db.execute(
            "UPDATE account SET is_active=?, updated_at=? WHERE account_number=?",
            (1 if is_active else 0, now, account_number),
        )
        self.db.commit()

    def get_settings(self) -> dict[str, str | None]:
        rows = self.db.execute("SELECT key, value FROM invoice_account_settings").fetchall()
        settings = {r["key"]: r["value"] for r in rows}
        return {
            "default_main_account": settings.get("default_main_account"),
            "default_misc_account": settings.get("default_misc_account"),
        }

    def set_settings(self, *, default_main_account: str | None, default_misc_account: str | None):
        self.db.execute(
            "INSERT INTO invoice_account_settings (key, value) VALUES ('default_main_account', ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (default_main_account,),
        )
        self.db.execute(
            "INSERT INTO invoice_account_settings (key, value) VALUES ('default_misc_account', ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (default_misc_account,),
        )
        self.db.commit()

    def get_project_account(self, project_id: int) -> str | None:
        row = self.db.execute(
            "SELECT account_number FROM project_account_map WHERE project_id=?",
            (project_id,),
        ).fetchone()
        return row["account_number"] if row else None

    def set_project_account(self, project_id: int, *, account_number: str | None, updated_by: int | None):
        now = _utcnow_iso()
        self.db.execute(
            """
            INSERT INTO project_account_map (project_id, account_number, updated_by, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(project_id) DO UPDATE SET
              account_number=excluded.account_number,
              updated_by=excluded.updated_by,
              updated_at=excluded.updated_at
            """,
            (project_id, account_number, updated_by, now),
        )
        self.db.commit()

    def list_project_mappings(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT p.project_id,
                   p.project AS project_name,
                   pam.account_number,
                   pam.updated_at
              FROM project p
              LEFT JOIN project_account_map pam ON pam.project_id = p.project_id
             ORDER BY p.project_id DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]


class CostCategoryAccountMapStore:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        ensure_accounting_schema(self.db)

    def list_mappings(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT cc.category_id AS cost_category_id,
                   cc.name AS cost_category_name,
                   cc.budget_category_key,
                   m.account_number,
                   a.name AS account_name,
                   m.updated_at
              FROM cost_category cc
              LEFT JOIN cost_category_account_map m ON m.cost_category_id = cc.category_id
              LEFT JOIN account a ON a.account_number = m.account_number
             ORDER BY cc.name
            """
        ).fetchall()
        return [dict(r) for r in rows]

    def get_account_for_cost_category(self, cost_category_id: int) -> str | None:
        row = self.db.execute(
            "SELECT account_number FROM cost_category_account_map WHERE cost_category_id=?",
            (int(cost_category_id),),
        ).fetchone()
        return row["account_number"] if row else None

    def set_mapping(self, cost_category_id: int, *, account_number: str | None, updated_by: int | None):
        now = _utcnow_iso()
        self.db.execute(
            """
            INSERT INTO cost_category_account_map (cost_category_id, account_number, updated_by, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(cost_category_id) DO UPDATE SET
              account_number=excluded.account_number,
              updated_by=excluded.updated_by,
              updated_at=excluded.updated_at
            """,
            (int(cost_category_id), account_number, updated_by, now),
        )
        self.db.commit()


class IncomingAllocationStore:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        ensure_accounting_schema(self.db)

    def list_active(self, incoming_id: int) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT a.*,
                   p.project AS project_name,
                   cc.name AS cost_category_name
              FROM incoming_invoice_allocation a
              LEFT JOIN project p ON p.project_id = a.project_id
              LEFT JOIN cost_category cc ON cc.category_id = a.cost_category_id
             WHERE a.incoming_id=? AND a.is_active=1
             ORDER BY a.allocation_id DESC
            """,
            (incoming_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def replace_single(
        self,
        incoming_id: int,
        *,
        account_number: str,
        project_id: int | None,
        cost_category_id: int | None = None,
        amount: float | None,
        currency: str | None,
        note: str | None,
        created_by: int | None,
    ) -> int:
        self.db.execute(
            "UPDATE incoming_invoice_allocation SET is_active=0 WHERE incoming_id=? AND is_active=1",
            (incoming_id,),
        )
        now = _utcnow_iso()
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO incoming_invoice_allocation (
              incoming_id, project_id, cost_category_id, account_number, amount, currency, note, is_active, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
            """,
            (incoming_id, project_id, cost_category_id, account_number, amount, currency, note, created_by, now),
        )
        self.db.commit()
        return int(cur.lastrowid)

    def replace_many(
        self,
        incoming_id: int,
        *,
        allocations: list[dict[str, Any]],
        created_by: int | None,
    ) -> list[int]:
        self.db.execute(
            "UPDATE incoming_invoice_allocation SET is_active=0 WHERE incoming_id=? AND is_active=1",
            (incoming_id,),
        )
        now = _utcnow_iso()
        ids: list[int] = []
        cur = self.db.cursor()
        for a in allocations:
            cur.execute(
                """
                INSERT INTO incoming_invoice_allocation (
                  incoming_id, project_id, cost_category_id, account_number, amount, currency, note, is_active, created_by, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
                """,
                (
                    incoming_id,
                    a.get("project_id"),
                    a.get("cost_category_id"),
                    a.get("account_number"),
                    a.get("amount"),
                    a.get("currency"),
                    a.get("note"),
                    created_by,
                    now,
                ),
            )
            ids.append(int(cur.lastrowid))
        self.db.commit()
        return ids
