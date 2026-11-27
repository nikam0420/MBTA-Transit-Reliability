"""Fetch and save one snapshot of MBTA predictions."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen


def fetch_predictions(route: str, limit: int) -> dict:
    query = urlencode({"filter[route]": route, "page[limit]": limit})
    url = f"https://api-v3.mbta.com/predictions?{query}"
    with urlopen(url, timeout=20) as response:
        payload = json.load(response)
    if not isinstance(payload.get("data"), list):
        raise ValueError("MBTA response is missing a data list")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--route", default="Red")
    parser.add_argument("--limit", type=int, choices=range(1, 101), default=10, metavar="1-100")
    parser.add_argument("--path-only", action="store_true", help="Print only the saved file path")
    args = parser.parse_args()

    try:
        payload = fetch_predictions(args.route, args.limit)
        captured_at = datetime.now(timezone.utc)
        snapshot = {"captured_at": captured_at.isoformat(), "route": args.route, "response": payload}
        output_dir = Path("data/raw")
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / f"{captured_at:%Y%m%dT%H%M%S%fZ}.json"
        with path.open("x", encoding="utf-8") as output:
            json.dump(snapshot, output, indent=2)
            output.write("\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Snapshot failed: {error}\n")
    if args.path_only:
        print(path)
    else:
        print(f"Saved {len(payload['data'])} predictions to {path}")


if __name__ == "__main__":
    main()
