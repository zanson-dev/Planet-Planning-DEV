from __future__ import annotations

from typing import Any


class OnboardingService:
    def __init__(self, db: Any, actor_user_id: int | None = None) -> None:
        self.db = db
        self.actor_user_id = actor_user_id

    def list_templates(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT template_id, name, description, created_at, updated_at
              FROM hr_onboarding_template
             ORDER BY created_at DESC, template_id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def create_template(self, payload: dict[str, Any]) -> dict[str, Any]:
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_onboarding_template (name, description, created_at, updated_at)
            VALUES (?, ?, datetime('now'), datetime('now'))
            """,
            (payload.get("name"), payload.get("description")),
        )
        self.db.commit()
        return self.get_template(int(cur.lastrowid)) or {"template_id": int(cur.lastrowid)}

    def get_template(self, template_id: int) -> dict[str, Any] | None:
        row = self.db.execute(
            """
            SELECT template_id, name, description, created_at, updated_at
              FROM hr_onboarding_template
             WHERE template_id=?
            """,
            (template_id,),
        ).fetchone()
        return dict(row) if row else None
