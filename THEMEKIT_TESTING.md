# Testing django-themekit in Your Django Project

This guide is for developers who want to test **which physical templates actually render** when using `django-themekit`.

It focuses specifically on ThemeKit's public testing API:

```python
from themekit.testing import (
    assert_template_used,
    assert_themed_template_used,
    use_theme,
)
```

The goal is simple:

> Make it easy to exercise both themed templates and their canonical fallbacks in a consuming Django project's real test suite.

This is especially useful for projects that:

- maintain partial themes;
- collect template coverage;
- need to prove a specific theme override rendered;
- need to prove the canonical fallback still renders;
- use tenant, session, user, or custom theme selection;
- want deterministic tests that do not depend on whatever theme happens to be configured in test settings.

---

## Why ThemeKit needs testing helpers

Consider a real Django application with these templates:

```text
atlas/appstore/acme/templates/
└── acme/
    └── webhook_events/
        ├── detail.html
        ├── list.html
        └── themes/
            └── phoenix/
                ├── detail.html
                └── list.html
```

A view still renders the canonical template name:

```python
return render(
    request,
    "acme/webhook_events/detail.html",
    context,
)
```

When Phoenix is active, ThemeKit resolves that canonical name to:

```text
acme/webhook_events/themes/phoenix/detail.html
```

When no theme is active, ThemeKit falls back to:

```text
acme/webhook_events/detail.html
```

That means a test suite can easily exercise only one physical template without realizing it.

For example, if the entire test environment always uses:

```python
THEMEKIT_THEME = "phoenix"
```

then:

```text
acme/webhook_events/themes/phoenix/detail.html
```

may receive excellent template coverage while:

```text
acme/webhook_events/detail.html
```

remains completely unexecuted.

ThemeKit's testing API exists to make both cases explicit and easy to test.

---

## Installation requirement

The testing helpers are included with `django-themekit`.

No separate pytest plugin is required.

Import them directly:

```python
from themekit.testing import (
    assert_template_used,
    assert_themed_template_used,
    use_theme,
)
```

They work with normal Django testing tools, including:

- pytest;
- pytest-django;
- Django `TestCase`;
- Django `SimpleTestCase`;
- Django's test `Client`;
- other test code that produces instrumented Django template responses.

---

# The three testing helpers

ThemeKit intentionally keeps the testing API small.

## `use_theme()`

Temporarily forces ThemeKit to select a specific theme or theme chain.

```python
with use_theme("phoenix"):
    response = client.get("/")
```

## `assert_template_used()`

Asserts that a specific physical Django template participated in rendering.

```python
assert_template_used(
    response,
    "pages/home.html",
)
```

## `assert_themed_template_used()`

Asserts that ThemeKit rendered a themed variant of a canonical template name.

```python
assert_themed_template_used(
    response,
    template_name="pages/home.html",
    theme="phoenix",
)
```

Together, these three helpers cover the normal testing needs of a ThemeKit-enabled project.

---

# `use_theme()`

`use_theme()` is the main testing context manager.

Use it when you want to control ThemeKit selection for one or more requests.

## Force one theme

```python
with use_theme("phoenix"):
    response = client.get("/")
```

Inside that context, ThemeKit selects:

```python
("phoenix",)
```

as the request-local theme chain.

## Force a theme chain

ThemeKit supports ordered fallback chains in production, and the testing API preserves that behavior.

```python
with use_theme(["customer", "phoenix"]):
    response = client.get("/")
```

The selected chain becomes:

```python
("customer", "phoenix")
```

The normal ThemeKit loader then performs its usual candidate resolution.

For:

```text
pages/home.html
```

the candidates are conceptually:

```text
pages/themes/customer/home.html
pages/themes/phoenix/home.html
themes/customer/pages/home.html
themes/phoenix/pages/home.html
pages/home.html
```

The first template found by the wrapped Django loaders wins.

---

# `use_theme(None)` is important

One of the most useful ThemeKit testing features is:

```python
with use_theme(None):
    response = client.get("/")
```

This means:

> Explicitly render this request without any active theme.

It does **not** mean:

> Use whatever `THEMEKIT_THEME` says.

For example, your test settings may contain:

```python
THEMEKIT_THEME = "phoenix"
```

Yet this still forces canonical rendering:

```python
with use_theme(None):
    response = client.get("/")
```

ThemeKit distinguishes internally between:

```text
no request-local theme state
```

and:

```text
an explicitly empty request-local theme chain
```

The difference matters:

```text
no request-local state
    -> THEMEKIT_THEME may be used

explicit empty request-local chain
    -> remain unthemed
```

That makes `use_theme(None)` ideal for testing canonical fallback templates.

---

# Why `use_theme()` is stronger than `override_settings()`

You could write:

```python
@override_settings(THEMEKIT_THEME="phoenix")
def test_something(client):
    ...
```

That is valid when the thing you are specifically testing is the configured setting.

But it is not always a reliable way to force a request theme.

ThemeKit's default request-selection priority may consider:

```text
session
user attribute
THEMEKIT_THEME
```

So this:

```python
@override_settings(THEMEKIT_THEME="phoenix")
```

does not necessarily guarantee Phoenix wins if the request already carries a higher-priority session or user theme.

By contrast:

```python
with use_theme("phoenix"):
```

temporarily installs a ThemeKit selector specifically for the test context.

That means it overrides the normal built-in selection policy.

Use `use_theme()` when your intent is:

> Render this request as Phoenix.

Use `override_settings(THEMEKIT_THEME=...)` when your intent is:

> Test the configured `THEMEKIT_THEME` behavior itself.

---

# `use_theme()` still exercises the real ThemeKit pipeline

The testing helper does not bypass ThemeKit's production machinery.

A request inside:

```python
with use_theme("phoenix"):
```

still follows the normal runtime path:

```text
use_theme()
    ↓
temporary THEMEKIT_SELECTOR
    ↓
ThemeMiddleware
    ↓
request-local ContextVar state
    ↓
ThemedLoader
    ↓
ThemeKit candidate generation
    ↓
wrapped Django loaders
    ↓
template rendering
```

That means your test still exercises:

- ThemeKit middleware;
- ThemeKit request-local state;
- ThemeKit resolution;
- ThemeKit loader integration;
- Django's real template loaders;
- Django template rendering.

The helper controls only **selection**.

It does not fabricate a rendered response.

---

# Basic themed-template test

Suppose your view renders:

```python
"acme/webhook_events/detail.html"
```

and Phoenix provides:

```text
acme/webhook_events/themes/phoenix/detail.html
```

A good test is:

```python
from django.urls import reverse

from themekit.testing import (
    assert_themed_template_used,
    use_theme,
)


def test_webhook_event_detail_uses_phoenix_template(
    client,
    webhook_event,
):
    with use_theme("phoenix"):
        response = client.get(
            reverse(
                "acme:webhook-event-detail",
                kwargs={"pk": webhook_event.pk},
            ),
        )

    assert response.status_code == 200

    assert_themed_template_used(
        response,
        template_name="acme/webhook_events/detail.html",
        theme="phoenix",
    )
```

Notice what the test does **not** repeat:

```text
acme/webhook_events/themes/phoenix/detail.html
```

Instead, it supplies:

```text
acme/webhook_events/detail.html
```

plus:

```text
phoenix
```

ThemeKit owns the path convention.

---

# Test the canonical fallback too

For the same view, test the ordinary template separately:

```python
from django.urls import reverse

from themekit.testing import (
    assert_template_used,
    use_theme,
)


def test_webhook_event_detail_uses_canonical_template(
    client,
    webhook_event,
):
    with use_theme(None):
        response = client.get(
            reverse(
                "acme:webhook-event-detail",
                kwargs={"pk": webhook_event.pk},
            ),
        )

    assert response.status_code == 200

    assert_template_used(
        response,
        "acme/webhook_events/detail.html",
    )
```

Now the test suite deliberately exercises both:

```text
acme/webhook_events/detail.html
```

and:

```text
acme/webhook_events/themes/phoenix/detail.html
```

This is exactly what you want when template coverage reports show one physical template at nearly 100% and the other at 0%.

---

# Recommended pattern: always test both sides of a themed override

When a canonical template and a themed physical override both contain meaningful logic, write two tests.

For example:

```text
reports/detail.html
reports/themes/phoenix/detail.html
```

Use:

```python
def test_report_detail_phoenix(client, report):
    with use_theme("phoenix"):
        response = client.get(
            reverse(
                "reports:detail",
                kwargs={"pk": report.pk},
            ),
        )

    assert_themed_template_used(
        response,
        template_name="reports/detail.html",
        theme="phoenix",
    )
```

and:

```python
def test_report_detail_canonical(client, report):
    with use_theme(None):
        response = client.get(
            reverse(
                "reports:detail",
                kwargs={"pk": report.pk},
            ),
        )

    assert_template_used(
        response,
        "reports/detail.html",
    )
```

This has two benefits:

1. ThemeKit resolution behavior is verified.
2. Both physical template implementations are actually rendered by the suite.

---

# `assert_template_used()`

Use `assert_template_used()` when you know the exact physical template path that should have rendered.

```python
assert_template_used(
    response,
    "pages/home.html",
)
```

It uses Django's template test instrumentation.

It does not:

- inspect HTML comments;
- search for template names inside response content;
- inspect ThemeKit internals;
- guess which loader won.

If the template participated in rendering, the assertion passes.

If it did not, the helper raises:

```python
AssertionError
```

---

# When to use `assert_template_used()`

Use it for:

- canonical fallback templates;
- explicitly named physical templates;
- non-themed templates;
- verifying parent or included templates;
- confirming exact Django template participation.

Example:

```python
with use_theme(None):
    response = client.get("/reports/")

assert_template_used(
    response,
    "reports/list.html",
)
```

---

# `assert_themed_template_used()`

Use this helper when you want to assert ThemeKit's themed physical resolution without duplicating ThemeKit's directory convention.

Example:

```python
assert_themed_template_used(
    response,
    template_name="pages/home.html",
    theme="phoenix",
)
```

For that canonical name, ThemeKit recognizes the valid Phoenix candidates:

```text
pages/themes/phoenix/home.html
themes/phoenix/pages/home.html
```

If either participated in rendering, the assertion passes.

This is useful because ThemeKit supports both:

- sibling/app-scoped overrides;
- global theme-tree overrides.

Your consuming test should not need to duplicate that knowledge.

---

# Sibling override example

Project structure:

```text
pages/
└── templates/
    └── pages/
        ├── home.html
        └── themes/
            └── phoenix/
                └── home.html
```

Test:

```python
with use_theme("phoenix"):
    response = client.get("/")

assert_themed_template_used(
    response,
    template_name="pages/home.html",
    theme="phoenix",
)
```

---

# Global override example

Project structure:

```text
templates/
├── pages/
│   └── home.html
└── themes/
    └── phoenix/
        └── pages/
            └── home.html
```

Use the exact same assertion:

```python
assert_themed_template_used(
    response,
    template_name="pages/home.html",
    theme="phoenix",
)
```

The test does not care which valid physical layout your project chose.

---

# Root template example: `base.html`

Root templates use ThemeKit's global form.

Given:

```text
templates/base.html
templates/themes/phoenix/base.html
```

and a child:

```django
{% extends "base.html" %}
```

test Phoenix inheritance:

```python
with use_theme("phoenix"):
    response = client.get("/some-page/")

assert_themed_template_used(
    response,
    template_name="base.html",
    theme="phoenix",
)
```

This verifies that:

```text
themes/phoenix/base.html
```

participated in rendering.

---

# Testing template inheritance

ThemeKit works naturally with `{% extends %}` because parent templates are resolved through Django's template engine.

Suppose:

```text
templates/
├── base.html
├── pages/
│   └── dashboard.html
└── themes/
    └── phoenix/
        └── base.html
```

and:

```django
{% extends "base.html" %}

{% block content %}
Dashboard
{% endblock %}
```

Test:

```python
def test_dashboard_inherits_phoenix_base(client):
    with use_theme("phoenix"):
        response = client.get("/dashboard/")

    assert_template_used(
        response,
        "pages/dashboard.html",
    )

    assert_themed_template_used(
        response,
        template_name="base.html",
        theme="phoenix",
    )
```

Now your test verifies both:

```text
ordinary child
themed parent
```

That pattern is useful for partial themes that override layouts but not every page.

---

# Testing a themed child and themed parent

Suppose both exist:

```text
pages/dashboard.html
pages/themes/phoenix/dashboard.html
base.html
themes/phoenix/base.html
```

Then:

```python
def test_dashboard_is_fully_phoenix(client):
    with use_theme("phoenix"):
        response = client.get("/dashboard/")

    assert_themed_template_used(
        response,
        template_name="pages/dashboard.html",
        theme="phoenix",
    )

    assert_themed_template_used(
        response,
        template_name="base.html",
        theme="phoenix",
    )
```

This verifies the entire themed inheritance chain.

---

# Testing theme chains

Theme chains are first-class ThemeKit behavior.

Suppose:

```python
with use_theme(["customer", "phoenix"]):
```

and only Phoenix has a matching override.

Test:

```python
def test_customer_falls_back_to_phoenix(client):
    with use_theme(["customer", "phoenix"]):
        response = client.get("/")

    assert_themed_template_used(
        response,
        template_name="pages/home.html",
        theme="phoenix",
    )
```

Remember:

```python
request.theme
```

represents the highest-priority selected theme:

```text
customer
```

while the actual physical template may come from:

```text
phoenix
```

because customer had no matching override.

That distinction is normal.

Selection answers:

> What themes are preferred?

Physical template assertions answer:

> Which template actually rendered?

---

# Testing chain context values

If your templates expose:

```django
{{ theme }}
{{ theme_chain|join:"," }}
```

you can test selection and physical fallback separately:

```python
def test_customer_chain_falls_back_to_phoenix(client):
    with use_theme(["customer", "phoenix"]):
        response = client.get("/")

    assert b"customer" in response.content
    assert b"customer,phoenix" in response.content

    assert_themed_template_used(
        response,
        template_name="pages/home.html",
        theme="phoenix",
    )
```

This proves:

```text
selected chain = customer, phoenix
actual template = phoenix
```

---

# Testing session themes

When you specifically want to test ThemeKit's built-in session selection, do not use `use_theme()` for that request.

Write the session normally:

```python
def test_session_theme_selects_preview(client):
    session = client.session
    session["theme"] = "preview"
    session.save()

    response = client.get("/")

    assert_themed_template_used(
        response,
        template_name="pages/home.html",
        theme="preview",
    )
```

If your project uses:

```python
THEMEKIT_SESSION_KEY = "ui_theme"
```

then write:

```python
session["ui_theme"] = "preview"
```

---

# Database-backed session note

Django's normal database-backed session engine writes to the database.

In pytest-django, this may require:

```python
@pytest.mark.django_db
```

or a database-enabled fixture.

If your test is only about ThemeKit session selection and you do not want database access, temporarily use Django's signed-cookie session backend:

```python
from django.test import override_settings


@override_settings(
    SESSION_ENGINE="django.contrib.sessions.backends.signed_cookies",
)
def test_session_theme(client):
    session = client.session
    session["theme"] = "preview"
    session.save()

    response = client.get("/")

    ...
```

This keeps the test focused on selection rather than database persistence.

---

# Testing user themes

When testing the built-in user attribute policy, authenticate or attach the normal user state your project uses.

For example, with:

```python
THEMEKIT_USER_ATTRIBUTE = "preferred_theme"
```

a project test might do:

```python
def test_user_preference_selects_phoenix(
    client,
    user,
):
    user.preferred_theme = "phoenix"
    user.save()

    client.force_login(user)

    response = client.get("/")

    assert_themed_template_used(
        response,
        template_name="pages/home.html",
        theme="phoenix",
    )
```

Use your application's real authentication and user fixtures.

---

# Testing custom selectors

If your project uses:

```python
THEMEKIT_SELECTOR = "config.themes.select_theme"
```

you should have some tests that exercise the real selector without `use_theme()`.

For example:

```python
def test_acme_tenant_selects_acme_theme(
    client,
    acme_tenant,
):
    response = client.get(
        "/",
        HTTP_HOST="acme.example.com",
    )

    assert_themed_template_used(
        response,
        template_name="pages/home.html",
        theme="acme",
    )
```

Then use `use_theme()` in unrelated page tests when you want deterministic template coverage without repeating tenant setup everywhere.

A healthy suite usually has both:

```text
selector-policy tests
```

and:

```text
template-rendering tests using use_theme()
```

---

# Testing explicit unthemed behavior from a custom selector

ThemeKit supports custom selectors that intentionally return `None`.

If that behavior matters to your application, test it directly:

```python
def test_plain_site_disables_theme(client):
    response = client.get(
        "/plain/",
    )

    assert_template_used(
        response,
        "pages/home.html",
    )
```

For tests that merely need an unthemed request regardless of selector policy, use:

```python
with use_theme(None):
```

---

# Testing partial themes

Partial themes are one of ThemeKit's main design goals.

Imagine:

```text
templates/
├── base.html
├── pages/
│   ├── home.html
│   ├── reports.html
│   └── settings.html
└── themes/
    └── phoenix/
        └── base.html
```

Phoenix only overrides `base.html`.

Test a page:

```python
def test_reports_uses_ordinary_page_with_phoenix_base(client):
    with use_theme("phoenix"):
        response = client.get("/reports/")

    assert_template_used(
        response,
        "pages/reports.html",
    )

    assert_themed_template_used(
        response,
        template_name="base.html",
        theme="phoenix",
    )
```

This proves the intended mixed resolution:

```text
ordinary child
+
themed parent
```

---

# Testing fallback when an override does not exist

Suppose Phoenix does not provide:

```text
pages/themes/phoenix/settings.html
```

but the ordinary template exists:

```text
pages/settings.html
```

Test:

```python
def test_settings_falls_back_when_phoenix_override_missing(client):
    with use_theme("phoenix"):
        response = client.get("/settings/")

    assert_template_used(
        response,
        "pages/settings.html",
    )
```

You can also explicitly prove the themed template was not used with Django's normal assertions if desired, but normally asserting the expected physical template is enough.

---

# Testing template includes

The assertion helper can verify templates pulled in with `{% include %}` because Django records templates participating in rendering.

Suppose:

```django
{% include "components/navigation.html" %}
```

Test:

```python
with use_theme(None):
    response = client.get("/")

assert_template_used(
    response,
    "components/navigation.html",
)
```

If ThemeKit themes the include:

```text
components/themes/phoenix/navigation.html
```

test:

```python
with use_theme("phoenix"):
    response = client.get("/")

assert_themed_template_used(
    response,
    template_name="components/navigation.html",
    theme="phoenix",
)
```

---

# Testing template coverage

ThemeKit itself does not depend on coverage.py or a template-coverage plugin.

That is intentional.

The testing API simply helps your suite deliberately execute the physical templates that your coverage tooling already measures.

Suppose your report shows:

```text
acme/webhook_events/detail.html                         0%
acme/webhook_events/themes/phoenix/detail.html        96%
```

That usually means your test suite only renders Phoenix.

Add:

```python
def test_detail_canonical(client, webhook_event):
    with use_theme(None):
        response = client.get(
            reverse(
                "acme:webhook-event-detail",
                kwargs={"pk": webhook_event.pk},
            ),
        )

    assert_template_used(
        response,
        "acme/webhook_events/detail.html",
    )
```

Now the canonical physical file actually executes.

Likewise, if the themed file has low coverage, add a deliberate themed request:

```python
def test_detail_phoenix(client, webhook_event):
    with use_theme("phoenix"):
        response = client.get(
            reverse(
                "acme:webhook-event-detail",
                kwargs={"pk": webhook_event.pk},
            ),
        )

    assert_themed_template_used(
        response,
        template_name="acme/webhook_events/detail.html",
        theme="phoenix",
    )
```

The testing API does not fake coverage.

It causes your real Django request to render the desired physical template.

---

# Recommended coverage strategy

For each meaningful themed endpoint, decide which physical templates contain behavior worth exercising.

A good pattern is:

```text
canonical rendering test
themed rendering test
```

For example:

```python
def test_webhook_event_list_canonical(...):
    with use_theme(None):
        response = client.get(...)

    assert_template_used(
        response,
        "acme/webhook_events/list.html",
    )
```

```python
def test_webhook_event_list_phoenix(...):
    with use_theme("phoenix"):
        response = client.get(...)

    assert_themed_template_used(
        response,
        template_name="acme/webhook_events/list.html",
        theme="phoenix",
    )
```

If the templates contain conditional branches, add test data that exercises those branches normally.

ThemeKit helps choose the physical template; it does not replace ordinary template-behavior testing.

---

# What `assert_themed_template_used()` expects

Always pass a canonical template name:

```python
template_name="pages/home.html"
```

Do not pass:

```python
template_name="pages/themes/phoenix/home.html"
```

The helper intentionally owns the conversion from canonical to themed candidates.

This keeps your tests insulated from ThemeKit internals.

---

# Empty theme names are invalid assertions

This is invalid:

```python
assert_themed_template_used(
    response,
    template_name="pages/home.html",
    theme="",
)
```

There is no meaningful themed candidate to assert.

Use:

```python
assert_template_used(...)
```

when asserting canonical rendering.

---

# Nested `use_theme()` contexts

Nested theme contexts are supported:

```python
with use_theme("phoenix"):
    response_one = client.get("/")

    with use_theme("minimal"):
        response_two = client.get("/")

    response_three = client.get("/")
```

Expected:

```text
response_one   -> phoenix
response_two   -> minimal
response_three -> phoenix
```

You can also nest an unthemed context:

```python
with use_theme("phoenix"):
    themed = client.get("/")

    with use_theme(None):
        canonical = client.get("/")

    themed_again = client.get("/")
```

This is useful when a single test compares two resolution modes.

---

# Keep the request inside the context

Do this:

```python
with use_theme("phoenix"):
    response = client.get("/")

assert response.status_code == 200
```

Do not do this:

```python
with use_theme("phoenix"):
    pass

response = client.get("/")
```

The selector override is active only inside the context.

---

# Assertions may occur outside the context

This is perfectly fine:

```python
with use_theme("phoenix"):
    response = client.get("/")

assert_themed_template_used(
    response,
    template_name="pages/home.html",
    theme="phoenix",
)
```

The response already contains Django's recorded template information.

---

# pytest example

```python
from __future__ import annotations

import pytest
from django.urls import reverse

from themekit.testing import (
    assert_template_used,
    assert_themed_template_used,
    use_theme,
)


@pytest.mark.django_db
def test_detail_both_rendering_modes(
    client,
    webhook_event,
):
    url = reverse(
        "acme:webhook-event-detail",
        kwargs={"pk": webhook_event.pk},
    )

    with use_theme("phoenix"):
        themed_response = client.get(url)

    assert_themed_template_used(
        themed_response,
        template_name="acme/webhook_events/detail.html",
        theme="phoenix",
    )

    with use_theme(None):
        canonical_response = client.get(url)

    assert_template_used(
        canonical_response,
        "acme/webhook_events/detail.html",
    )
```

Whether `django_db` is needed depends on your view and fixtures, not ThemeKit itself.

---

# Django `TestCase` example

```python
from django.test import TestCase
from django.urls import reverse

from themekit.testing import (
    assert_themed_template_used,
    use_theme,
)


class WebhookEventThemeTests(TestCase):
    def test_detail_uses_phoenix(self) -> None:
        event = create_webhook_event()

        with use_theme("phoenix"):
            response = self.client.get(
                reverse(
                    "acme:webhook-event-detail",
                    kwargs={"pk": event.pk},
                ),
            )

        assert_themed_template_used(
            response,
            template_name="acme/webhook_events/detail.html",
            theme="phoenix",
        )
```

The testing API is not pytest-specific.

---

# Testing error templates

If your project themes:

```text
404.html
themes/phoenix/404.html
```

and allows themed error templates, you can test:

```python
with use_theme("phoenix"):
    response = client.get("/definitely-missing/")

assert response.status_code == 404

assert_themed_template_used(
    response,
    template_name="404.html",
    theme="phoenix",
)
```

If:

```python
THEMEKIT_DISABLE_ERROR_TEMPLATES = True
```

then assert the canonical template instead:

```python
assert_template_used(
    response,
    "404.html",
)
```

---

# Testing a list of templates systematically

Large projects may have many endpoints with both canonical and themed versions.

A parametrized test can help:

```python
import pytest

from themekit.testing import (
    assert_themed_template_used,
    use_theme,
)


@pytest.mark.parametrize(
    ("url_name", "template_name"),
    [
        (
            "acme:webhook-event-list",
            "acme/webhook_events/list.html",
        ),
        (
            "acme:webhook-event-detail-index",
            "acme/webhook_events/detail.html",
        ),
    ],
)
def test_phoenix_templates(
    client,
    url_name,
    template_name,
):
    with use_theme("phoenix"):
        response = client.get(reverse(url_name))

    assert response.status_code == 200

    assert_themed_template_used(
        response,
        template_name=template_name,
        theme="phoenix",
    )
```

Use parametrization only when the endpoint setup is genuinely similar. Do not sacrifice clear behavioral tests just to reduce line count.

---

# Recommended testing layers

For a mature ThemeKit project, think in three layers.

## Layer 1: selector-policy tests

Test your real selection rules.

Examples:

```text
session preview wins
user preference wins
tenant hostname selects tenant theme
staff preview parameter selects preview theme
custom selector may disable theming
```

These tests normally do **not** use `use_theme()` because they are testing selection itself.

## Layer 2: template-resolution tests

Use `use_theme()` to deterministically verify:

```text
Phoenix physical template renders
canonical fallback renders
theme chain falls through correctly
base.html resolves correctly
includes resolve correctly
```

These tests focus on ThemeKit integration rather than selection policy.

## Layer 3: template behavior / coverage tests

Once the correct physical template is selected, exercise its actual branches:

```text
empty state
populated state
permission branch
error message
pagination
conditional buttons
forms
tables
tenant-specific content
```

ThemeKit controls which file renders. Your ordinary test data controls which branches inside that file execute.

---

# A practical coverage workflow

If a coverage report shows:

```text
canonical template     0%
Phoenix template      97%
```

do this:

1. Find the view or endpoint that renders the canonical template name.
2. Add a test using `use_theme(None)`.
3. Assert the canonical physical template with `assert_template_used()`.
4. Supply data that exercises important template branches.
5. Keep or add a separate Phoenix test using `use_theme("phoenix")`.
6. Assert the themed physical variant with `assert_themed_template_used()`.
7. Re-run template coverage.
8. Repeat only where physical templates contain meaningful separate behavior.

The goal is not to mechanically force every template to 100%.

The goal is to make intentional rendering modes visible in the test suite.

---

# Anti-patterns

## Do not hard-code ThemeKit's sibling path everywhere

Avoid:

```python
assert_template_used(
    response,
    "pages/themes/phoenix/home.html",
)
```

when your real intent is:

> Assert that Phoenix themed the canonical `pages/home.html`.

Prefer:

```python
assert_themed_template_used(
    response,
    template_name="pages/home.html",
    theme="phoenix",
)
```

Direct physical assertions are still valid when you truly want to assert that exact path, but the themed helper is more resilient to ThemeKit path conventions.

---

## Do not mutate ThemeKit internal state directly

Avoid reaching into:

```python
themekit.state
```

from consuming-project tests just to force a theme.

Prefer:

```python
with use_theme("phoenix"):
```

The testing API exists so consuming projects do not depend on ThemeKit's internal state representation.

---

## Do not rely only on response content to infer the template

This:

```python
assert b"Phoenix" in response.content
```

may prove content, but it does not prove which physical template produced it.

Use:

```python
assert_themed_template_used(...)
```

when physical template selection matters.

---

## Do not use only `THEMEKIT_THEME` for every rendering test

If your application also supports session, user, tenant, or custom selector behavior, global settings can make tests accidentally depend on unrelated selection state.

Use:

```python
use_theme()
```

for deterministic rendering tests.

---

## Do not add a pytest fixture just to wrap `use_theme()` unless it adds value

This is already concise:

```python
with use_theme("phoenix"):
```

A local fixture is fine if your project needs additional setup, but ThemeKit intentionally keeps its public testing API independent of pytest.

---

# Example: acme coverage pair

For the structure:

```text
acme/webhook_events/detail.html
acme/webhook_events/themes/phoenix/detail.html
```

use:

```python
from themekit.testing import (
    assert_template_used,
    assert_themed_template_used,
    use_theme,
)
```

Phoenix:

```python
def test_webhook_detail_phoenix(
    client,
    webhook_event,
):
    url = reverse(
        "acme:webhook-event-detail",
        kwargs={"pk": webhook_event.pk},
    )

    with use_theme("phoenix"):
        response = client.get(url)

    assert response.status_code == 200

    assert_themed_template_used(
        response,
        template_name="acme/webhook_events/detail.html",
        theme="phoenix",
    )
```

Canonical:

```python
def test_webhook_detail_canonical(
    client,
    webhook_event,
):
    url = reverse(
        "acme:webhook-event-detail",
        kwargs={"pk": webhook_event.pk},
    )

    with use_theme(None):
        response = client.get(url)

    assert response.status_code == 200

    assert_template_used(
        response,
        "acme/webhook_events/detail.html",
    )
```

That pair makes the intended resolution modes explicit and gives template-coverage tooling a real opportunity to execute both files.

---

# Quick reference

Force Phoenix:

```python
with use_theme("phoenix"):
    response = client.get(url)
```

Force chain:

```python
with use_theme(["customer", "phoenix"]):
    response = client.get(url)
```

Force no theme:

```python
with use_theme(None):
    response = client.get(url)
```

Assert canonical physical template:

```python
assert_template_used(
    response,
    "pages/home.html",
)
```

Assert themed variant from canonical name:

```python
assert_themed_template_used(
    response,
    template_name="pages/home.html",
    theme="phoenix",
)
```

Assert themed base:

```python
assert_themed_template_used(
    response,
    template_name="base.html",
    theme="phoenix",
)
```

---

# The core testing principle

ThemeKit's testing API is intentionally narrow.

It does not try to replace Django's test framework.

It gives consuming projects three things:

```text
force selection
verify physical template
verify themed physical template
```

That is enough to write deterministic tests for:

- themed rendering;
- canonical fallback;
- partial themes;
- template inheritance;
- theme chains;
- template coverage;
- real-world migration from unthemed to themed templates.

The important distinction is:

> ThemeKit controls **which physical template renders**. Your project tests still control **what behavior inside that template is exercised**.

Use the testing API to choose the rendering mode, then test the page exactly as you would any other Django response.
