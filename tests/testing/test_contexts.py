"""
tests/testing/test_contexts.py

Tests for ThemeKit's testing context managers.
"""

from __future__ import annotations

from django.test import Client, override_settings

from themekit.testing import use_theme


@override_settings(THEMEKIT_THEME="customer")
def test_use_theme_forces_selected_theme(
    client: Client,
) -> None:
    """The test theme should override normal configured selection."""
    with use_theme("phoenix"):
        response = client.get("/")

    assert response.status_code == 200
    assert response.content.decode().strip() == (
        "phoenix home|theme=phoenix|chain=phoenix"
    )


@override_settings(THEMEKIT_THEME="phoenix")
def test_use_theme_none_forces_unthemed_rendering(
    client: Client,
) -> None:
    """None should force ordinary template resolution."""
    with use_theme(None):
        response = client.get("/")

    assert response.status_code == 200
    assert response.content.decode().strip() == ("ordinary home|theme=none|chain=")


@override_settings(
    SESSION_ENGINE="django.contrib.sessions.backends.signed_cookies",
)
def test_use_theme_overrides_session_selection(
    client: Client,
) -> None:
    """The testing selector should override session theme selection."""
    session = client.session
    session["theme"] = "customer"
    session.save()

    with use_theme("phoenix"):
        response = client.get("/")

    assert response.status_code == 200
    assert response.content.decode().strip() == (
        "phoenix home|theme=phoenix|chain=phoenix"
    )


def test_use_theme_accepts_theme_chain(
    client: Client,
) -> None:
    """Testing should support ThemeKit's normal fallback chains."""
    with use_theme(["missing", "phoenix"]):
        response = client.get("/")

    assert response.status_code == 200
    assert response.content.decode().strip() == (
        "phoenix home|theme=missing|chain=missing,phoenix"
    )


@override_settings(THEMEKIT_THEME="customer")
def test_use_theme_restores_configuration_after_context(
    client: Client,
) -> None:
    """Leaving the context should restore normal theme selection."""
    with use_theme("phoenix"):
        themed_response = client.get("/")

    ordinary_response = client.get("/")

    assert "phoenix home" in themed_response.content.decode()
    assert "ordinary home" in ordinary_response.content.decode()


@override_settings(THEMEKIT_THEME="phoenix")
def test_use_theme_supports_nested_contexts(
    client: Client,
) -> None:
    """Nested testing contexts should restore preceding selections."""
    with use_theme("phoenix"):
        first_response = client.get("/")

        with use_theme(None):
            second_response = client.get("/")

        third_response = client.get("/")

    assert "phoenix home" in first_response.content.decode()
    assert "ordinary home" in second_response.content.decode()
    assert "phoenix home" in third_response.content.decode()
