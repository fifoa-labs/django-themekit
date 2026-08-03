"""
src/themekit/loaders.py

Django template loader providing ThemeKit override resolution.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Final

from django.template import Origin, Template, TemplateDoesNotExist
from django.template.loaders.base import Loader as BaseLoader

from .conf import error_templates_are_disabled
from .resolution import iter_template_candidates
from .state import get_active_theme_chain

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from django.template.engine import Engine

ERROR_TEMPLATE_NAMES: Final[frozenset[str]] = frozenset(
    {
        "400.html",
        "403.html",
        "404.html",
        "500.html",
    },
)


def is_error_template(template_name: str) -> bool:
    """Return whether the name is a standard Django error template."""
    return template_name in ERROR_TEMPLATE_NAMES


class ThemedLoader(BaseLoader):
    """Resolve themed candidates through configured Django loaders."""

    def __init__(
        self,
        engine: Engine,
        loaders: Sequence[Any],
    ) -> None:
        """Initialize the wrapped template loaders."""
        super().__init__(engine)
        self.loaders = engine.get_template_loaders(loaders)

    def get_template(
        self,
        template_name: str,
        skip: list[Origin] | None = None,
    ) -> Template:
        """Return the first matching themed or ordinary template."""
        themes = get_active_theme_chain()

        candidates: Iterator[str]

        if error_templates_are_disabled() and is_error_template(template_name):
            candidates = iter((template_name,))
        else:
            candidates = iter_template_candidates(template_name, themes)

        chain: list[TemplateDoesNotExist] = []

        for candidate in candidates:
            for loader in self.loaders:
                try:
                    return loader.get_template(candidate, skip=skip)
                except TemplateDoesNotExist as exc:
                    chain.append(exc)

        raise TemplateDoesNotExist(
            template_name,
            chain=chain,
        )

    def get_template_sources(  # pragma: no cover
        self,
        template_name: str,
    ) -> Iterator[Origin]:
        """Yield matching origins from the wrapped loaders."""
        for loader in self.loaders:
            yield from loader.get_template_sources(template_name)

    def reset(self) -> None:  # pragma: no cover
        """Reset state maintained by the wrapped loaders."""
        for loader in self.loaders:
            loader.reset()
