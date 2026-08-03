"""
src/themekit/resolution.py

Template candidate generation for ThemeKit resolution.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .state import ThemeChain

THEME_DIRECTORY = "themes"


def iter_template_candidates(
    template_name: str,
    themes: ThemeChain,
) -> Iterator[str]:
    """Yield template candidates in ThemeKit resolution order."""
    if _is_explicitly_themed(template_name):
        yield template_name
        return

    if "/" in template_name:
        prefix, leaf = template_name.rsplit("/", 1)

        for theme in themes:
            yield f"{prefix}/{THEME_DIRECTORY}/{theme}/{leaf}"

    for theme in themes:
        yield f"{THEME_DIRECTORY}/{theme}/{template_name}"

    yield template_name


def _is_explicitly_themed(template_name: str) -> bool:
    """Return whether a template name already targets a themed path."""
    parts = template_name.split("/")
    return THEME_DIRECTORY in parts
