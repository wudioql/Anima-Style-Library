#!/usr/bin/env python3
"""Check one explicitly requested curated sample-image URL.

This is not a library scanner and has no scheduler.  The URL must occur in
artists.json.  Run only when the user explicitly requests a check of that URL;
requests do not download or read image bodies.  A one-byte Range GET is used
only when a server rejects HEAD with 405/501.
"""
import argparse
import json
import ssl
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "data/url_liveness_report.json"
USER_AGENT = "Anima-Style-Library-liveness/1.0"


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def load_library_urls():
    library = json.loads((ROOT / "artists.json").read_text(encoding="utf-8"))
    urls = []
    seen = set()
    for unit in library["core_units"]:
        for url in unit.get("sample_images", []):
            if url not in seen:
                seen.add(url)
                urls.append(url)
    return urls


def request_status(url, method, timeout, context):
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    if method == "GET_RANGE":
        headers["Range"] = "bytes=0-0"
    request = Request(url, headers=headers, method="HEAD" if method == "HEAD" else "GET")
    # The response body is deliberately never read, including for GET_RANGE.
    with urlopen(request, timeout=timeout, context=context) as response:
        return response.status, response.geturl(), method


def check_url(url, timeout, context):
    started = utc_now()
    try:
        status, final_url, method = request_status(url, "HEAD", timeout, context)
    except HTTPError as exc:
        if exc.code in {405, 501}:
            try:
                status, final_url, method = request_status(url, "GET_RANGE", timeout, context)
            except HTTPError as fallback_exc:
                status, final_url, method = fallback_exc.code, url, "GET_RANGE"
                error = str(fallback_exc)
            except (URLError, TimeoutError, OSError) as fallback_exc:
                status, final_url, method = None, url, "GET_RANGE"
                error = str(fallback_exc)
            else:
                error = ""
        else:
            status, final_url, method = exc.code, url, "HEAD"
            error = str(exc)
    except (URLError, TimeoutError, OSError) as exc:
        status, final_url, method = None, url, "HEAD"
        error = str(exc)
    else:
        error = ""
    return {
        "url": url,
        "host": urlparse(url).netloc,
        "status": status,
        "ok": status is not None and 200 <= status < 400,
        "method": method,
        "finalUrl": final_url,
        "error": error[:500],
        "checkedAt": started,
    }


def write_report(path, results):
    hosts = {}
    for result in results:
        host = result.get("host") or "unknown"
        hosts.setdefault(host, {"total": 0, "ok": 0, "failed": 0})
        hosts[host]["total"] += 1
        hosts[host]["ok" if result.get("ok") else "failed"] += 1
    report = {
        "schemaVersion": 1,
        "source": "artists.json",
        "checkedAt": utc_now(),
        "complete": True,
        "total": len(results),
        "checked": len(results),
        "ok": sum(bool(r.get("ok")) for r in results),
        "failed": sum(not bool(r.get("ok")) for r in results),
        "hosts": hosts,
        "results": results,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="check one curated artists.json URL")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--timeout", type=float, default=8.0, help="timeout per request in seconds")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be > 0")

    if args.url not in set(load_library_urls()):
        parser.error("--url must be a curated artists.json URL")

    result = check_url(args.url, args.timeout, ssl.create_default_context())
    write_report(args.output, [result])
    print(
        f"done: 1 checked, {int(result['ok'])} ok, {int(not result['ok'])} failed; "
        f"report={args.output}",
        flush=True,
    )


if __name__ == "__main__":
    main()
