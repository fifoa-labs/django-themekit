"""
src/themekit/apps.py

Django application configuration for ThemeKit.
"""

from __future__ import annotations

from django.apps import AppConfig


class ThemeKitConfig(AppConfig):
    """Configure the ThemeKit Django application."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "themekit"
    verbose_name = "ThemeKit"

    def ready(self) -> None:
        """Register ThemeKit's Django system checks."""
        from . import checks  # noqa: F401, PLC0415
