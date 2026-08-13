"""
src/themekit/testing/assertions.py

Reusable assertions for testing ThemeKit template resolution.
"""

from __future__ import annotations

from typing import Any

from django.test import SimpleTestCase

from themekit.conf import normalize_theme_chain
from themekit.resolution import iter_template_candidates


def assert_template_used(
    response: Any,
    template_name: str,
) -> None:
    """Assert that a Django response rendered the expected template."""
    case = SimpleTestCase()
    case.assertTemplateUsed(response, template_name)


def assert_themed_template_used(
    response: Any,
    *,
    template_name: str,
    theme: str,
) -> None:
    """Assert that a themed variant of a canonical template rendered."""
    chain = normalize_theme_chain(theme)

    if not chain:
        msg = "theme must contain a non-empty theme name."
        raise ValueError(msg)

    themed_candidates = tuple(
        candidate
        for candidate in iter_template_candidates(
            template_name,
            chain,
        )
        if candidate != template_name
    )

    if not themed_candidates:
        msg = "template_name must be a canonical, unthemed template name."
        raise ValueError(msg)

    for candidate in themed_candidates:
        try:
            assert_template_used(response, candidate)
        except AssertionError:
            continue

        return

    expected = ", ".join(repr(candidate) for candidate in themed_candidates)
    msg = (
        "No themed template was rendered for "
        f"{template_name!r}. Expected one of: {expected}."
    )
    raise AssertionError(msg)
