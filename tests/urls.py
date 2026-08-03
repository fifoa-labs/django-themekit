"""
tests/urls.py

URL configuration for ThemeKit's test suite.
"""

from __future__ import annotations

from django.urls import URLPattern, URLResolver, path

from tests.testapp.views import home, inherited

urlpatterns: list[URLPattern | URLResolver] = [
    path("", home, name="home"),
    path("inherited/", inherited, name="inherited"),
]
