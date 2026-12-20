"""Supabase'in istek başına 1.000 satır sınırını aşan okumalar."""

from typing import Any, Callable


PAGE_SIZE = 1000


def fetch_all(build_query: Callable[[], Any], page_size: int = PAGE_SIZE) -> list[dict]:
    """Read every page of a query.

    ``build_query`` must return a fresh, uniquely ordered query on every call;
    otherwise rows can repeat or go missing between pages.
    """
    rows: list[dict] = []
    while True:
        page = (
            build_query()
            .range(len(rows), len(rows) + page_size - 1)
            .execute()
            .data
            or []
        )
        if not page:
            return rows
        rows.extend(page)
