from __future__ import annotations

from typing import Any

<<<<<<< Updated upstream
from services.user_service import UserService as AuthService
=======
from services.auth_service import AuthService
>>>>>>> Stashed changes
from utils.login_throttle import check_login_allowed, clear_login_throttle, record_failed_login


class AuthMutationService:
    def __init__(
        self,
        db: Any,
        *,
        app: Any,
        auth_service_cls: type = AuthService,
        logger: Any = None,
        username_hasher: Any = None,
    ) -> None:
        self.db = db
        self.app = app
        self.auth_service = auth_service_cls(db)
        self.logger = logger
        self.username_hasher = username_hasher

    def attempt_login(
        self,
        *,
        username: str | None,
        password: str | None,
        remote_addr: str | None,
        request_meta: dict[str, Any],
    ) -> dict[str, Any]:
        throttle = check_login_allowed(self.app, username=username, remote_addr=remote_addr)
        if not throttle["allowed"]:
            self._log(
                event_type="auth.login_throttled",
                level="warning",
                actor_user_id=None,
                status_code=429,
                request_meta=request_meta,
                message="login_throttled",
                payload={"username_hash": self._hash_username(username), "retry_after": throttle["retry_after"]},
            )
            return {
                "status": "throttled",
                "retry_after": throttle["retry_after"],
                "error": "För många inloggningsförsök. Försök igen om en stund.",
            }

        user = self.auth_service.login(username, password)
        if user:
            clear_login_throttle(self.app, username=username, remote_addr=remote_addr)
            self._log(
                event_type="auth.login_success",
                level="info",
                actor_user_id=user.get("user_id") or user.get("id"),
                status_code=200,
                request_meta=request_meta,
                payload={"username_hash": self._hash_username(username)},
            )
            return {"status": "success", "user": user}

        failed = record_failed_login(self.app, username=username, remote_addr=remote_addr)
        self._log(
            event_type="auth.login_failed",
            level="warning",
            actor_user_id=None,
            status_code=401,
            request_meta=request_meta,
            message="invalid_credentials",
            payload={
                "username_hash": self._hash_username(username),
                "failed_attempts": failed["count"],
                "throttled": failed["blocked"],
            },
        )
        return {
            "status": "throttled" if failed["blocked"] else "invalid_credentials",
            "retry_after": failed["retry_after"],
            "error": (
                "För många inloggningsförsök. Försök igen om en stund."
                if failed["blocked"]
                else "Fel användare eller lösenord"
            ),
        }

    def register(
        self,
        *,
        username: str,
        password: str,
        email_address: str,
        role_id: str | None,
<<<<<<< Updated upstream
        request_meta: dict[str, Any],
    ) -> None:
        parsed_role_id = int(role_id) if role_id else None
        try:
            self.auth_service.register(username, password, email_address, parsed_role_id)
        except ValueError as exc:
            self._log(
                event_type="auth.register_failed",
                level="warning",
                actor_user_id=None,
                status_code=400,
                request_meta=request_meta,
                message="invalid_registration",
                payload={"username_hash": self._hash_username(username)},
            )
            raise exc
        self._log(
            event_type="auth.register_success",
            level="info",
            actor_user_id=None,
            status_code=201,
            request_meta=request_meta,
            payload={"username_hash": self._hash_username(username)},
        )
=======
    ) -> None:
        parsed_role_id = int(role_id) if role_id else None
        self.auth_service.register(username, password, email_address, parsed_role_id)
>>>>>>> Stashed changes

    def logout(self, *, user: dict[str, Any] | None, request_meta: dict[str, Any]) -> None:
        uid = None
        try:
            uid = (user or {}).get("user_id") or (user or {}).get("id")
        except Exception:
            uid = None
        self._log(
            event_type="auth.logout",
            level="info",
            actor_user_id=uid,
            status_code=200,
            request_meta=request_meta,
            payload=None,
        )

<<<<<<< Updated upstream
    def log_session_started(self, *, user: dict[str, Any], request_meta: dict[str, Any]) -> None:
        uid = user.get("user_id") or user.get("id")
        try:
            actor_user_id = int(uid) if uid is not None else None
        except (TypeError, ValueError):
            actor_user_id = None
        self._log(
            event_type="auth.session_started",
            level="info",
            actor_user_id=actor_user_id,
            status_code=200,
            request_meta=request_meta,
            payload={"roles": list(user.get("roles") or [])},
        )

=======
>>>>>>> Stashed changes
    def _hash_username(self, username: str | None) -> str | None:
        if not username or not self.username_hasher:
            return None
        return self.username_hasher(username)

    def _log(
        self,
        *,
        event_type: str,
        level: str,
        actor_user_id: int | None,
        status_code: int,
        request_meta: dict[str, Any],
        message: str | None = None,
        payload: dict[str, Any] | None = None,
    ) -> None:
        if not self.logger:
            return
        self.logger.log_event(
            event_type=event_type,
            level=level,
            actor_user_id=actor_user_id,
            request_id=request_meta.get("request_id"),
            route=request_meta.get("route"),
            method=request_meta.get("method"),
            status_code=status_code,
            duration_ms=None,
            ip=request_meta.get("ip"),
            user_agent=request_meta.get("user_agent"),
            message=message,
            payload=payload,
        )
