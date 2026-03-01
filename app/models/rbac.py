from dataclasses import dataclass


@dataclass
class Role:
    role_id: int | None
    role_name: str
    role_description: str | None = None


@dataclass
class Permission:
    permission_id: int | None
    permission_name: str
    permission_description: str | None = None
    group_id: int | None = None


@dataclass
class RolePermission:
    role_id: int
    permission_id: int


@dataclass
class UserRole:
    user_id: int
    role_id: int
