from __future__ import annotations

import os


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "PP_MOBILE_DATABASE_URI", "sqlite:///planet_planner_mobile.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv("PP_MOBILE_JWT_SECRET_KEY", "change-me-in-production")

    # Companion integration switches. The current baseline still runs in demo mode,
    # but the adapter shape is now explicit so the companion can move toward the
    # main app instead of keeping a permanent parallel auth model.
    MOBILE_AUTH_MODE = os.getenv("PP_MOBILE_AUTH_MODE", "demo")
    MAIN_APP_AUTH_BRIDGE = os.getenv("PP_MOBILE_MAIN_APP_AUTH_BRIDGE", "planned")
    MAIN_APP_SHARED_PROJECTS_MODE = os.getenv(
        "PP_MOBILE_SHARED_PROJECTS_MODE", "planned"
    )
