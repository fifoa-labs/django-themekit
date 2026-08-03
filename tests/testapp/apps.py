"""
tests/testapp/apps.py

Django application configuration for ThemeKit integration tests.
"""

from __future__ import annotations

from django.apps import AppConfig


class TestAppConfig(AppConfig):
    """Configure the ThemeKit integration-test application."""

    name = "tests.testapp"
    label = "themekit_testapp"
