"""Generate the GitHub Activity plates from the public contribution calendar.

Usage (CI):    GITHUB_TOKEN=... python -I scripts/generate_activity.py --login OWNER --out DIR
Usage (local): python -I scripts/generate_activity.py --from-json snapshot.json --out DIR

Guarantees
- Reads only `user.contributionsCollection.contributionCalendar`: the aggregated daily counts that GitHub already
  shows publicly on the profile. No repository, organization or private data is requested.
- Standard library only; fonts come from the pinned subsets (ME_FONTS_OFFLINE=1 is forced), so the run never needs
  the network beyond the GitHub API and the output is deterministic for the same data.
- Transient API failures (5xx, 429, secondary rate limits) are retried with backoff; anything else fails fast.
- All four files are rendered and validated in memory first. On any failure nothing is written and the process
  exits non-zero, so the previously published plates stay in place.
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import pathlib
import sys
import tempfile
import time
import urllib.error
import urllib.request

os.environ["ME_FONTS_OFFLINE"] = "1"
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import activity, fonts  # noqa: E402
import validate_assets  # noqa: E402

API = "https://api.github.com/graphql"
QUERY = """query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}"""
OUTPUTS = {  # file name -> (mobile, animated)
    "activity.svg": (False, True),
    "activity-mobile.svg": (True, True),
    "activity-static.svg": (False, False),
    "activity-mobile-static.svg": (True, False),
}
RETRYABLE = {429, 500, 502, 503, 504}


class FetchError(RuntimeError):
    pass


def fetch_calendar(login: str, token: str, attempts: int = 4) -> dict:
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    delay = 2.0
    for attempt in range(1, attempts + 1):
        req = urllib.request.Request(API, data=body, method="POST", headers={
            "Authorization": f"bearer {token}", "Content-Type": "application/json",
            "User-Agent": "profile-metrics-workflow", "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (fixed https host)
                raw = resp.read()
        except urllib.error.HTTPError as exc:
            wait = _retry_after(exc.headers, delay)
            # primary limit (remaining == 0) or secondary limit (403 with Retry-After)
            secondary = exc.code == 403 and ("retry-after" in exc.headers or exc.headers.get("x-ratelimit-remaining") == "0")
            if (exc.code in RETRYABLE or secondary) and attempt < attempts and wait <= 120:
                print(f"GitHub API returned {exc.code}; retrying in {wait:.0f}s ({attempt}/{attempts})")
                time.sleep(wait)
                delay *= 2
                continue
            raise FetchError(f"GitHub API returned HTTP {exc.code}") from None
        except (OSError, http.client.HTTPException) as exc:  # URLError, timeouts, resets, incomplete reads
            if attempt < attempts:
                print(f"network error ({exc.__class__.__name__}); retrying in {delay:.0f}s ({attempt}/{attempts})")
                time.sleep(delay)
                delay *= 2
                continue
            raise FetchError("GitHub API unreachable") from None
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            raise FetchError("GitHub API returned a non-JSON response") from None
        if payload.get("errors"):
            raise FetchError("GraphQL errors: " + "; ".join(str(e.get("message", "?"))[:120] for e in payload["errors"]))
        try:
            return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        except (KeyError, TypeError):
            raise FetchError("unexpected response shape (user not found?)") from None
    raise FetchError("retries exhausted")


def _retry_after(headers, default: float) -> float:
    if headers.get("retry-after", "").isdigit():
        return float(headers["retry-after"])
    reset = headers.get("x-ratelimit-reset", "")
    if headers.get("x-ratelimit-remaining") == "0" and reset.isdigit():
        return max(1.0, float(reset) - time.time())
    return default


def render(calendar: dict) -> dict[str, str]:
    activity.validate(calendar)
    return {name: activity.build(calendar, mobile, animated).render() for name, (mobile, animated) in OUTPUTS.items()}


def check_and_write(files: dict[str, str], out: pathlib.Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        staged = pathlib.Path(tmp)
        problems = []
        for name, data in files.items():
            target = staged / name
            target.write_text(data, encoding="utf-8", newline="\n")
            problems += [f"{name}: {e}" for e in validate_assets.check(target)]
        if problems:
            raise SystemExit("validation failed; nothing written:\n  " + "\n  ".join(problems))
        out.mkdir(parents=True, exist_ok=True)
        for name in files:  # same-directory temp + rename: each file is replaced atomically
            part = out / f".{name}.part"
            part.write_bytes((staged / name).read_bytes())
            os.replace(part, out / name)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="directory that receives the four SVG files")
    ap.add_argument("--login", default=os.environ.get("GITHUB_REPOSITORY_OWNER", ""))
    ap.add_argument("--from-json", help="use a saved GraphQL response instead of calling the API")
    args = ap.parse_args()
    try:
        if args.from_json:
            data = json.loads(pathlib.Path(args.from_json).read_text(encoding="utf-8"))
            calendar = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        else:
            token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
            if not token or not args.login:
                print("GITHUB_TOKEN and --login are required", file=sys.stderr)
                return 2
            calendar = fetch_calendar(args.login, token)
        files = render(calendar)
    except (FetchError, activity.CalendarError, fonts.FontUnavailable, ValueError, KeyError, TypeError) as exc:
        print(f"activity not updated: {exc}", file=sys.stderr)
        return 1
    check_and_write(files, pathlib.Path(args.out))
    sm = activity.summarize(calendar)
    print(f"activity ok: {sm['total']} contributions, {sm['span']}, {len(files)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
