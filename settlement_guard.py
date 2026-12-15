"""Verify that a BIST settlement date has one trusted price per instrument."""

from __future__ import annotations

import argparse
import os
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any

from bist_constituents import stocks_for_settlement_date

if TYPE_CHECKING:
    from supabase import Client


BENCHMARKS = {"XU100", "XU030", "XTUMY"}
TRUSTED_SOURCES = {"yahoo_finance", "bigpara", "borsa_istanbul"}


def expected_symbols(target_date: date) -> set[str]:
    return BENCHMARKS | set(stocks_for_settlement_date(target_date))


def inspect_price_set(client: Any, target_date: date) -> tuple[set[str], set[str]]:
    expected = expected_symbols(target_date)
    response = (
        client.table("daily_prices")
        .select("symbol,source")
        .eq("date", target_date.isoformat())
        .execute()
    )
    present = {
        row["symbol"]
        for row in response.data
        if row.get("symbol") in expected and row.get("source") in TRUSTED_SOURCES
    }
    return expected, present


def write_github_output(path: str | None, complete: bool, count: int) -> None:
    if not path:
        return
    with Path(path).open("a", encoding="utf-8") as output:
        output.write(f"complete={'true' if complete else 'false'}\n")
        output.write(f"price_count={count}\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    parser.add_argument("--github-output")
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()

    target_date = date.fromisoformat(args.date)
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("Supabase credentials are required")

    from supabase import create_client

    expected, present = inspect_price_set(create_client(url, key), target_date)
    missing = sorted(expected - present)
    complete = not missing and len(present) == len(expected)
    write_github_output(args.github_output, complete, len(present))

    print(
        f"{target_date}: {len(present)}/{len(expected)} güvenilir kapanış fiyatı"
    )
    if missing:
        print("Eksik semboller: " + ", ".join(missing))
    if args.require_complete and not complete:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
