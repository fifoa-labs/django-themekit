"""
tests/test_apps.py

Tests for the ThemeKit Django application configuration.
"""

from __future__ import annotations

from django.apps import apps


def test_themekit_app_config() -> None:
    """Django should register the ThemeKit application correctly."""
    config = apps.get_app_config("themekit")

    assert config.name == "themekit"
    assert config.verbose_name == "ThemeKit"
