#!/usr/bin/env python3
"""Optional browser regression for the single-file UI (Playwright, not CI).

Run from any checkout with Playwright installed:
  python3 tests/browser_smoke.py --url http://127.0.0.1:8765/anima_style_library.html
Set ANIMA_CHROMIUM_EXECUTABLE to use a particular Chromium binary. External
requests are aborted; the test checks UI behavior, not CDN availability.
"""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlencode, urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "anima_style_library.html"


def portable_url(value):
    """Keep file:// reports portable while leaving HTTP URLs unchanged."""
    parts = urlsplit(value)
    if parts.scheme != "file":
        return value
    try:
        relative = Path(unquote(parts.path)).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return value
    suffix = ("?" + parts.query) if "?" in value else ""
    if "#" in value:
        suffix += "#" + parts.fragment
    return relative + suffix


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=HTML.as_uri(), help="URL of the built HTML")
    parser.add_argument("--output", default=str(ROOT / "tests/ui-verification-20261229.json"))
    parser.add_argument("--executable", default=os.environ.get("ANIMA_CHROMIUM_EXECUTABLE"))
    args = parser.parse_args()
    base = args.url
    library = json.loads((ROOT / "artists.json").read_text(encoding="utf-8"))
    units = library["core_units"]
    artists = [u for u in units if u["type"] == "artist"]
    artist_tags = {u["tag"] for u in artists}
    results = {"url": portable_url(base), "checks": {}, "page_errors": []}

    def check(name, condition, details=None):
        results["checks"][name] = {"passed": bool(condition), "details": details}
        if not condition:
            raise AssertionError(f"{name}: {details}")

    def query(page):
        return parse_qs(urlsplit(page.url).query, keep_blank_values=True)

    def source_query(page):
        return [value for item in query(page).get("sources", []) for value in item.split(",")]

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=args.executable or None,
            headless=True,
            args=["--no-sandbox"],
        )
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page_errors = []
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        base_parts = urlsplit(base)

        def route_request(route):
            url = route.request.url
            parts = urlsplit(url)
            allowed = (
                parts.scheme in {"file", "data", "blob"}
                or (parts.scheme in {"http", "https"} and parts.netloc == base_parts.netloc)
            )
            route.continue_() if allowed else route.abort()

        page.route("**/*", route_request)

        def go(query_string=""):
            page.goto(base + query_string, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(120)

        def tags(target=page):
            return target.locator("article.card h3.tag").all_text_contents()

        go()
        check("default_726_cards", page.locator("article.card").count() == 726)
        check("overview_four_layers", page.locator(".layercard").count() == 4)
        check("overview_open_by_default", page.locator("#overview").evaluate("e => e.open"))
        check("default_result_count", page.locator("#n").inner_text() == "显示 726 / 726")
        check("overview_no_duplicate_tabs", page.locator("#layers, .tab").count() == 0)
        check("overview_no_show_all_button", page.locator("#overviewall").count() == 0)
        check("overview_no_clear_button", page.locator("#overviewclear").count() == 0)
        check("fingerprint_visible_prefix_removed", not any("风格指纹" in x for x in page.locator(".fp .lab2").all_text_contents()))
        check("sort_filter_same_row", page.locator("#sortby").evaluate("e => { const a = e.getBoundingClientRect(), b = document.getElementById('filtertoggle').getBoundingClientRect(); return e.closest('.row') === document.getElementById('filtertoggle').closest('.row') && Math.abs(a.y - b.y) < 2; }"))
        check("display_settings_outside_filter_panel", page.locator("#displaypanel #srcs").count() == 1 and page.locator("#displaypanel #copyesc").count() == 1 and page.locator("#filterpanel #srcs, #filterpanel #copyesc").count() == 0 and page.locator("#copyesc").is_checked())
        results["desktop"] = {
            "dom_nodes": page.evaluate("document.getElementsByTagName('*').length"),
            "body_scroll_height": page.evaluate("document.body.scrollHeight"),
        }

        page.locator('.layercard[data-layer="T6"]').click()
        page.wait_for_timeout(80)
        check("overview_filters_T6", page.locator("article.card").count() == 54)
        check("overview_url_layer", query(page).get("layer") == ["T6"])
        check("overview_pressed_state", page.locator('.layercard[data-layer="T6"]').get_attribute("aria-pressed") == "true")
        check("overview_selected_layer_note", "已选 1/4" not in page.locator("#overviewnote").inner_text() and "当前层：IP 硬覆写" in page.locator("#overviewnote").inner_text() and "再点当前层取消" in page.locator("#overviewnote").inner_text())
        page.locator('.layercard[data-layer="T7"]').click()
        page.wait_for_timeout(80)
        check("overview_single_switch_T7", page.locator("article.card").count() == 16 and query(page).get("layer") == ["T7"])
        check("overview_single_pressed_states", page.locator('.layercard[data-layer="T6"]').get_attribute("aria-pressed") == "false" and page.locator('.layercard[data-layer="T7"]').get_attribute("aria-pressed") == "true")
        page.locator('.layercard[data-layer="T7"]').click()
        page.wait_for_timeout(80)
        check("overview_toggle_off_restores_726", page.locator("article.card").count() == 726 and query(page).get("layer") is None)
        check("overview_none_means_all_pressed_states", page.locator('.layercard[aria-pressed="true"]').count() == 0)
        page.locator("#overview summary").click()
        check("overview_can_collapse", not page.locator("#overview").evaluate("e => e.open"))
        page.locator("#q").fill("wlop")
        page.wait_for_timeout(80)
        check("search_reopens_overview", page.locator("#overview").evaluate("e => e.open"))

        go("?layer=T6")
        check("legacy_single_layer_deep_link", page.locator("article.card").count() == 54 and page.locator('.layercard[aria-pressed="true"]').count() == 1)
        go("?layers=artist")
        check("plural_layer_alias_deep_link", page.locator("article.card").count() == 624 and query(page).get("layer") == ["artist"])
        go("?layer=T6,T7")
        check("legacy_comma_link_uses_first_layer", page.locator("article.card").count() == 54 and query(page).get("layer") == ["T6"])

        go()
        default_first = tags()[0]
        page.locator("#sortdir").click()
        page.wait_for_timeout(80)
        check("name_desc_url", query(page).get("dir") == ["desc"])
        check("name_desc_changes_order", tags()[0] != default_first, {"before": default_first, "after": tags()[0]})

        go("?layer=artist")
        page.locator("#sortby").select_option("volume")
        page.wait_for_timeout(80)
        volume_tags = tags()
        expected_max = max((u for u in artists if isinstance(u.get("volume_raw"), (int, float))), key=lambda u: u["volume_raw"])["tag"]
        missing_volume = {u["tag"] for u in artists if not isinstance(u.get("volume_raw"), (int, float))}
        check("volume_desc_first", volume_tags[0] == expected_max, {"actual": volume_tags[0], "expected": expected_max})
        check("volume_missing_last", volume_tags[-1] in missing_volume, volume_tags[-1])
        check("volume_url", query(page).get("sort") == ["volume"])
        check("volume_metric_badges_shown", page.locator("article.card .mval").count() == len(missing_volume) + len({u["tag"] for u in artists if isinstance(u.get("volume_raw"), (int, float)) and u["prompt_layer"] == "artist"}))
        check("volume_metric_first_value", page.locator("article.card .mval").first.text_content().replace(",", "") == str(max(u["volume_raw"] for u in artists if isinstance(u.get("volume_raw"), (int, float)) and u["prompt_layer"] == "artist")))
        check("volume_missing_marker_is_dash", all(b.text_content() == "—" for b in page.locator("article.card .mval.miss").all()))
        check("volume_legend_states_source", "Theta 快照 post_count（非实际训练帖数）" in page.locator("#sortnote").text_content())
        page.locator("#sortdir").click()
        page.wait_for_timeout(80)
        expected_min = min((u for u in artists if isinstance(u.get("volume_raw"), (int, float))), key=lambda u: u["volume_raw"])["tag"]
        check("volume_asc_first", tags()[0] == expected_min, {"actual": tags()[0], "expected": expected_min})
        check("volume_asc_missing_last", tags()[-1] in missing_volume, tags()[-1])
        check("volume_asc_url", query(page).get("dir") == ["asc"])
        check("volume_asc_first_value", page.locator("article.card .mval").first.text_content().replace(",", "") == str(min(u["volume_raw"] for u in artists if isinstance(u.get("volume_raw"), (int, float)) and u["prompt_layer"] == "artist")))

        go("?layer=artist")
        page.locator("#sortby").select_option("unique")
        page.wait_for_timeout(80)
        unique_tags = tags()
        expected_unique = max((u for u in artists if isinstance(u.get("uniqueness_raw"), (int, float))), key=lambda u: u["uniqueness_raw"])["tag"]
        missing_unique = {u["tag"] for u in artists if not isinstance(u.get("uniqueness_raw"), (int, float))}
        check("unique_desc_first", unique_tags[0] == expected_unique, {"actual": unique_tags[0], "expected": expected_unique})
        check("unique_missing_last", unique_tags[-1] in missing_unique, unique_tags[-1])
        check("unique_metric_first_value", page.locator("article.card .mval").first.text_content() == str(max(u["uniqueness_raw"] for u in artists if isinstance(u.get("uniqueness_raw"), (int, float)) and u["prompt_layer"] == "artist")))
        check("unique_legend_states_source", "CLIP+KNN 风格独特性，非帖数/质量" in page.locator("#sortnote").text_content())

        go("?layer=artist&sort=name")
        check("name_sort_hides_metric_badges", page.locator("article.card .mval").count() == 0)
        go("?layer=T6&sort=volume")
        check("style_layer_leaves_metric_empty", page.locator("article.card .mval").count() == 0)

        go()
        page.locator("#sortby").select_option("random")
        page.wait_for_timeout(80)
        random_one = tags()
        check("random_seed_url", query(page).get("seed") == ["1"])
        page.locator("#shuffle").click()
        page.wait_for_timeout(80)
        random_two = tags()
        check("shuffle_changes_seed", query(page).get("seed") == ["2"])
        check("shuffle_changes_order", random_two != random_one)
        page.reload(wait_until="domcontentloaded")
        page.wait_for_timeout(120)
        check("random_reload_reproducible", tags() == random_two)
        page.locator('.layercard[data-layer="artist"]').click()
        page.wait_for_timeout(80)
        check("random_filter_preserves_relative_order", tags() == [tag for tag in random_two if tag in artist_tags])

        go()
        check("default_source_theta", page.locator("input[data-source]:checked").count() == 1 and page.locator('input[data-source="thetacursed"]').is_checked())
        page.locator('input[data-source="animadex"]').check()
        page.wait_for_timeout(80)
        check("sources_url_roundtrip", set(source_query(page)) == {"thetacursed", "animadex"}, portable_url(page.url))
        page.reload(wait_until="domcontentloaded")
        page.wait_for_timeout(120)
        check("sources_reload_checked", page.locator("input[data-source]:checked").count() == 2)
        page.locator('input[data-source="thetacursed"]').uncheck()
        page.wait_for_timeout(80)
        check("single_source_url", source_query(page) == ["animadex"])
        page.locator('input[data-source="animadex"]').uncheck()
        page.wait_for_timeout(80)
        check("empty_sources_url", source_query(page) == [""] and page.locator("article.card img").count() == 0, portable_url(page.url))
        page.reload(wait_until="domcontentloaded")
        page.wait_for_timeout(120)
        check("empty_sources_reload", page.locator("input[data-source]:checked").count() == 0 and page.locator("article.card img").count() == 0)

        go("?layer=artist&sort=unique&dir=asc&sources=animadex")
        check("deep_link_combines_state", page.locator("article.card").count() == 624 and page.locator('input[data-source="animadex"]').is_checked() and query(page).get("sort") == ["unique"] and query(page).get("dir") == ["asc"])

        clear_state = {
            "layer": "T6", "medium": "赛璐璐平涂", "tone": "高饱和绚丽",
            "head": "顶流", "sort": "unique", "dir": "asc",
            "sources": "animadex", "q": "zzzz-no-such-tag-zzzz",
        }
        clear_query = urlencode(clear_state)
        go("?" + clear_query)
        check("clear_test_reaches_empty_state", page.locator(".empty").count() == 1)
        check("clear_test_sets_all_content_filters", all(key in query(page) for key in ("layer", "medium", "tone", "head", "q")))
        page.locator("#copyesc").uncheck()
        page.evaluate("window.__clearMarker = 'kept'")
        page.locator(".empty button.clearbtn").click()
        page.wait_for_timeout(150)
        check("clear_filters_no_reload", page.evaluate("window.__clearMarker") == "kept")
        check("clear_filters_resets_content", page.locator("article.card").count() == 726 and all(query(page).get(key) is None for key in ("layer", "medium", "tone", "head", "q")) and page.locator("#q").input_value() == "" and page.locator("#d-medium .chip.on, #d-tone .chip.on, #d-head .chip.on").count() == 0)
        check("clear_filters_preserves_display_and_sort", query(page).get("sort") == ["unique"] and query(page).get("dir") == ["asc"] and set(source_query(page)) == {"animadex"} and not page.locator("#copyesc").is_checked())
        go("?" + clear_query)
        page.locator("#copyesc").uncheck()
        page.evaluate("window.__mainClearMarker = 'kept'")
        page.locator("#clear").click()
        page.wait_for_timeout(120)
        check("clear_button_no_reload", page.evaluate("window.__mainClearMarker") == "kept" and all(query(page).get(key) is None for key in ("layer", "medium", "tone", "head", "q")) and query(page).get("sort") == ["unique"])
        check("clear_button_preserves_display_and_sort", set(source_query(page)) == {"animadex"} and not page.locator("#copyesc").is_checked())

        mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        mobile_errors = []
        mobile.on("pageerror", lambda error: mobile_errors.append(str(error)))
        mobile.route("**/*", route_request)
        mobile.goto(base, wait_until="domcontentloaded", timeout=60000)
        mobile.wait_for_timeout(120)
        mobile_metrics = mobile.evaluate("""() => ({
          viewport: innerWidth,
          bodyWidth: document.body.scrollWidth,
          columns: getComputedStyle(document.querySelector('#overviewgrid')).gridTemplateColumns.split(' ').length,
          firstCardY: document.querySelector('article.card').getBoundingClientRect().y,
          filterHidden: document.querySelector('#filterpanel').hidden
        })""")
        check("mobile_no_horizontal_overflow", mobile_metrics["bodyWidth"] <= mobile_metrics["viewport"], mobile_metrics)
        check("mobile_overview_two_columns", mobile_metrics["columns"] == 2, mobile_metrics)
        check("mobile_first_card_near_viewport", mobile_metrics["firstCardY"] < 844, mobile_metrics)
        check("mobile_filter_collapsed", mobile_metrics["filterHidden"])
        mobile.locator('.layercard[data-layer="T7"]').click()
        mobile.wait_for_timeout(80)
        check("mobile_overview_filter", mobile.locator("article.card").count() == 16)
        mobile.goto(base + "?sources=animadex", wait_until="domcontentloaded", timeout=60000)
        mobile.wait_for_timeout(120)
        check("mobile_source_deep_link_display_visible", mobile.locator("#displaypanel").is_visible() and mobile.locator("#filterpanel").evaluate("e => e.hidden") and mobile.locator('input[data-source="animadex"]').is_checked())
        results["mobile"] = mobile_metrics
        results["mobile"]["page_errors"] = mobile_errors

        # The single-file artifact must also work without an HTTP server.
        file_page = browser.new_page()
        file_errors = []
        file_page.on("pageerror", lambda error: file_errors.append(str(error)))
        file_page.goto(HTML.as_uri() + "?layer=artist&sort=unique&sources=animadex", wait_until="domcontentloaded", timeout=60000)
        file_page.wait_for_timeout(120)
        check("file_url_deep_link", file_page.locator("article.card").count() == 624 and file_page.locator('input[data-source="animadex"]').is_checked(), portable_url(file_page.url))
        results["file_url"] = portable_url(file_page.url)
        results["file_url_page_errors"] = file_errors
        results["page_errors"] = page_errors + mobile_errors + file_errors
        check("no_javascript_page_errors", not results["page_errors"], results["page_errors"])

        raw = HTML.read_bytes()
        results["html_bytes"] = len(raw)
        results["html_gzip9_bytes"] = len(gzip.compress(raw, compresslevel=9, mtime=0))
        results["html_sha256"] = hashlib.sha256(raw).hexdigest()
        results["artifact"] = "anima_style_library.html"
        results["checks_passed"] = len(results["checks"])
        browser.close()

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"checks_passed": results["checks_passed"], "html_bytes": results["html_bytes"], "html_gzip9_bytes": results["html_gzip9_bytes"], "output": str(output)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
