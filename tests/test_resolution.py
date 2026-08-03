"""
tests/test_resolution.py

Tests for ThemeKit template candidate generation.
"""

from __future__ import annotations

import pytest

from themekit.resolution import iter_template_candidates


@pytest.mark.parametrize(
    ("template_name", "themes", "expected"),
    [
        (
            "pages/home.html",
            ("phoenix",),
            [
                "pages/themes/phoenix/home.html",
                "themes/phoenix/pages/home.html",
                "pages/home.html",
            ],
        ),
        (
            "pages/home.html",
            ("custom", "phoenix"),
            [
                "pages/themes/custom/home.html",
                "pages/themes/phoenix/home.html",
                "themes/custom/pages/home.html",
                "themes/phoenix/pages/home.html",
                "pages/home.html",
            ],
        ),
        (
            "pages/account/profile.html",
            ("phoenix",),
            [
                "pages/account/themes/phoenix/profile.html",
                "themes/phoenix/pages/account/profile.html",
                "pages/account/profile.html",
            ],
        ),
        (
            "base.html",
            ("phoenix",),
            [
                "themes/phoenix/base.html",
                "base.html",
            ],
        ),
        (
            "base.html",
            ("custom", "phoenix"),
            [
                "themes/custom/base.html",
                "themes/phoenix/base.html",
                "base.html",
            ],
        ),
        (
            "pages/home.html",
            (),
            [
                "pages/home.html",
            ],
        ),
    ],
)
def test_iter_template_candidates(
    template_name: str,
    themes: tuple[str, ...],
    expected: list[str],
) -> None:
    """Candidate paths should follow ThemeKit's resolution order."""
    assert list(iter_template_candidates(template_name, themes)) == expected


@pytest.mark.parametrize(
    "template_name",
    [
        "themes/phoenix/base.html",
        "themes/phoenix/pages/home.html",
        "pages/themes/phoenix/home.html",
        "pages/account/themes/phoenix/profile.html",
    ],
)
def test_explicitly_themed_template_is_not_rewritten(
    template_name: str,
) -> None:
    """Explicit themed paths should be resolved exactly as requested."""
    candidates = iter_template_candidates(
        template_name,
        ("custom", "phoenix"),
    )

    assert list(candidates) == [template_name]
