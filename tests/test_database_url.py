"""The driver behind a plain `postgresql://` URL has to be one that is installed.

Neon hands out `postgresql://…` with no driver named, and SQLAlchemy decides which one
that means. The rest of the suite cannot notice when it changes its mind: testcontainers
builds a URL that names psycopg2 explicitly. On 2026-12-23 an unpinned SQLAlchemy 2.1
passed every test and then failed the production deploy at `create_app()`.
"""

from __future__ import annotations

from sqlalchemy import create_engine


def test_a_plain_postgres_url_uses_an_installed_driver() -> None:
    engine = create_engine("postgresql://user:pass@localhost/db")
    assert engine.dialect.driver == "psycopg2"
