"""
tests/testapp/views.py

Views used by ThemeKit integration tests.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from django.shortcuts import render

if TYPE_CHECKING:
    from django.http import HttpRequest, HttpResponse


def home(request: HttpRequest) -> HttpResponse:
    """Render the integration-test home template."""
    return render(request, "pages/home.html")


def inherited(request: HttpRequest) -> HttpResponse:
    """Render a template that inherits from the root base template."""
    return render(request, "pages/inherited.html")
