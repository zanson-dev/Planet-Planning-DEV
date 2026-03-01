from dao.base import BaseDAO


class AuditDAO(BaseDAO):
    def list(self, limit: int = 200):
        return self.db.execute(
            """
            SELECT audit_id, actor_user_id, entity_type, entity_id, action, payload_json, created_at
              FROM hr_audit_log
             ORDER BY created_at DESC
             LIMIT ?
            """,
            (limit,),
        ).fetchall()

    def create(self, actor_user_id: int | None, entity_type: str, entity_id: int | None, action: str, payload_json: str | None):
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_audit_log (actor_user_id, entity_type, entity_id, action, payload_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                actor_user_id,
                entity_type,
                entity_id,
                action,
                payload_json,
                self._now(),
            ),
        )
        self.db.commit()
        return cur.lastrowid
