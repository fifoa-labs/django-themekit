"""
tests/test_integration.py

End-to-end tests for ThemeKit's Django integration.
"""

from __future__ import annotations

from django.test import Client, override_settings


def test_existing_template_renders_without_configured_theme(
    client: Client,
) -> None:
    """ThemeKit should preserve ordinary Django rendering by default."""
    response = client.get("/")

    assert response.status_code == 200
    assert response.content.decode().strip() == ("ordinary home|theme=none|chain=")


@override_settings(THEMEKIT_THEME="phoenix")
def test_configured_theme_selects_override_end_to_end(
    client: Client,
) -> None:
    """A configured theme should select its matching template override."""
    response = client.get("/")

    assert response.status_code == 200
    assert response.content.decode().strip() == (
        "phoenix home|theme=phoenix|chain=phoenix"
    )


@override_settings(THEMEKIT_THEME="phoenix")
def test_missing_override_falls_back_end_to_end(
    client: Client,
) -> None:
    """Missing themed templates should fall back through normal Django lookup."""
    response = client.get("/missing-override/")

    assert response.status_code == 404


def test_inheritance_uses_ordinary_base_without_theme(
    client: Client,
) -> None:
    """Normal inheritance should remain unchanged without a theme."""
    response = client.get("/inherited/")

    assert response.status_code == 200
    assert response.content.decode().strip() == ("ordinary base:inherited content")


@override_settings(THEMEKIT_THEME="phoenix")
def test_inheritance_uses_themed_base(
    client: Client,
) -> None:
    """An unchanged extends tag should resolve the themed base template."""
    response = client.get("/inherited/")

    assert response.status_code == 200
    assert response.content.decode().strip() == ("phoenix base:inherited content")
