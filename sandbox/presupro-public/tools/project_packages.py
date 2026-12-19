"""Offline only. Run outside the site checkout against a reviewed EUR seed."""
import argparse
from datetime import date
import json
from pathlib import Path
import sqlite3
from contextlib import closing


def project(seed, output, price_date):
    if seed["currency"] != "EUR":
        raise ValueError("Expected EUR")
    rows = []
    for item in seed["packages"]:
        slug = item["slug"]
        if item.get("visible_on_website") is not True:
            continue
        if slug not in {f"{kind}-{level}" for kind in ("bathroom", "reforma-integral")
                        for level in ("basic", "standard", "premium")}:
            continue
        low, high = item["public_from"], item.get("public_to")
        if (type(low) is not int or low <= 0 or
                (high is not None and (type(high) is not int or high < low)) or
                item["price_mode"] != ("from" if high is None else "range")):
            raise ValueError("Review package bounds")
        rows.append((slug, low, high, date.fromisoformat(price_date).isoformat()))
    if not rows:
        raise ValueError("No visible packages")
    output.touch(exist_ok=False)
    try:
        with closing(sqlite3.connect(output)) as db, db:
            db.execute("CREATE TABLE public_packages(slug TEXT PRIMARY KEY, low INTEGER, high INTEGER, price_date TEXT)")
            db.executemany("INSERT INTO public_packages VALUES (?,?,?,?)", rows)
    except Exception:
        output.unlink()
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--price-date", required=True)
    args = parser.parse_args()
    project(json.loads(args.seed.read_text()), args.output, args.price_date)
