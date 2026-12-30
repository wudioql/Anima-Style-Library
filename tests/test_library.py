#!/usr/bin/env python3
"""Regression tests for schema v0.4 (stdlib unittest, no dependencies).

Covers: semantic validator (mutations must be rejected), search
normalization bench (mirrors template.html norm()), size budget.
Run: python3 -m unittest discover -s tests -v
"""
import copy
import gzip
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


validate = load_module("validate_library", ROOT / "scripts/validate_library.py")
builder = load_module("build_html", ROOT / "scripts/build_html.py")
LIBRARY = json.loads((ROOT / "artists.json").read_text(encoding="utf-8"))


def norm(s):
    """Mirror of template.html norm(): case/underscore/@/paren/escape-insensitive."""
    s = (s or "").lower().replace("\\(", " ").replace("\\)", " ")
    s = re.sub(r"[@_()]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


HEAD_MARKS = json.loads((ROOT / "data/head_marks.json").read_text(encoding="utf-8"))["marks"]
LAYER_LABEL = {"artist": "画师骨架", "T5": "氛围软注入", "T6": "IP 硬覆写", "T7": "媒介滤镜"}

def _subseq(needle, hay):
    i = 0
    for ch in hay:
        if i < len(needle) and ch == needle[i]:
            i += 1
    return i == len(needle)

def search(query):
    """Mirror of template.html: tokenized fuzzy match over haystack fields.

    Every query token must hit the unit's hay (substring) or, for tokens
    of length>=3, appear as a subsequence of one compact field
    (tag / name_zh / ip display, spaces removed).
    """
    toks = norm(query).split()
    reg = {e["id"]: e["display"] for e in LIBRARY["ip_registry"]}
    hits = []
    for u in LIBRARY["core_units"]:
        ip = reg.get(u.get("ip_id"), "")
        dims = " ".join(v for axis in ("medium", "tone", "subject")
                        for v in (u.get("dimensions") or {}).get(axis) or [])
        marks = " ".join((HEAD_MARKS.get(u["tag"]) or {}).get("marks") or [])
        hay = norm(" ".join([
            u["tag"], u.get("name_zh", ""), u.get("style_fingerprint_zh", ""),
            u.get("usage_notes", ""), " ".join(u.get("aliases") or []), u.get("prompt_pack", ""), ip, dims,
            marks, LAYER_LABEL.get(u["prompt_layer"], u["prompt_layer"]),
            "" if u["prompt_layer"] == "artist" else u["prompt_layer"], u.get("tier", ""),
        ]))
        compacts = [norm(x).replace(" ", "") for x in (u["tag"], u.get("name_zh", ""), ip) if x]
        if all(t in hay or (len(t) >= 3 and any(_subseq(t, c) for c in compacts)) for t in toks):
            hits.append(u["tag"])
    return hits


class TestSemanticValidator(unittest.TestCase):
    def test_clean_library_passes(self):
        stats = validate.validate_data(copy.deepcopy(LIBRARY))
        self.assertEqual(stats["coreUnits"], 726)

    def assertRejected(self, mutate):
        lib = copy.deepcopy(LIBRARY)
        mutate(lib)
        with self.assertRaises(validate.ValidationError):
            validate.validate_data(lib)

    def test_bogus_tier_rejected(self):
        self.assertRejected(lambda d: d["core_units"][0].update(tier="T9_BOGUS"))

    def test_style_tier_field_rejected(self):
        def m(d):
            s = [u for u in d["core_units"] if u["type"] == "style"][0]
            s["tier"] = "T3"
        self.assertRejected(m)

    def test_artist_tier_formula_mismatch_rejected(self):
        def m(d):
            a = [u for u in d["core_units"] if u["type"] == "artist"][0]
            a["tier"] = "T3" if a.get("tier") != "T3" else "T0"
        self.assertRejected(m)

    def test_bogus_category_rejected(self):
        self.assertRejected(lambda d: d["core_units"][0].update(category="不存在分类"))

    def test_bogus_dimension_value_rejected(self):
        self.assertRejected(lambda d: d["core_units"][0]["dimensions"].update(medium=["不存在画法"]))

    def test_wrong_prompt_layer_rejected(self):
        self.assertRejected(lambda d: d["core_units"][0].update(prompt_layer="T6"))

    def test_cross_unit_alias_rejected(self):
        self.assertRejected(lambda d: d["core_units"][0].update(aliases=["@wlop"]))

    def test_dead_field_rejected(self):
        self.assertRejected(lambda d: d["core_units"][0].update(verified="unverified"))

    def test_markdown_fingerprint_rejected(self):
        self.assertRejected(lambda d: d["core_units"][0].update(style_fingerprint_zh="**x**"))

    def test_unknown_ip_rejected(self):
        self.assertRejected(lambda d: d["core_units"][1].update(ip_id="nope"))

    def test_zero_image_without_pending_rejected(self):
        def mut(d):
            for u in d["core_units"]:
                if u["type"] == "artist" and u.get("sample_images"):
                    u["sample_images"] = []
                    u.pop("images_pending", None)
                    return
            raise AssertionError("no imaged artist found to mutate")
        self.assertRejected(mut)


class TestHeadMarks(unittest.TestCase):
    def setUp(self):
        self.marks = copy.deepcopy(validate.load_head_marks())
        self.artist_tags = {u["tag"] for u in LIBRARY["core_units"] if u["type"] == "artist"}

    def test_clean_head_marks_pass(self):
        validate.validate_head_marks(self.marks, self.artist_tags)
        self.assertEqual(len(self.marks), 33)

    def test_bogus_head_mark_rejected(self):
        self.marks["@wlop"]["marks"] = ["不存在标记"]
        with self.assertRaises(validate.ValidationError):
            validate.validate_head_marks(self.marks, self.artist_tags)

    def test_unknown_tag_rejected(self):
        self.marks["@nope"] = {"marks": ["顶流"], "reason": "x"}
        with self.assertRaises(validate.ValidationError):
            validate.validate_head_marks(self.marks, self.artist_tags)

    def test_reason_required(self):
        self.marks["@wlop"]["reason"] = ""
        with self.assertRaises(validate.ValidationError):
            validate.validate_head_marks(self.marks, self.artist_tags)

    def test_duplicate_mark_rejected(self):
        self.marks["@wlop"]["marks"] = ["顶流", "顶流"]
        with self.assertRaises(validate.ValidationError):
            validate.validate_head_marks(self.marks, self.artist_tags)


class TestSourceOrder(unittest.TestCase):
    def test_theta_first_default_single(self):
        meta = builder.build_meta(copy.deepcopy(LIBRARY))
        self.assertEqual([s["id"] for s in meta["sources"]],
                         ["thetacursed", "animadex", "mooshie2", "mooshie1"])
        self.assertEqual(meta["default_source"], "thetacursed")
        self.assertEqual(meta["head_counts"], {"顶流": 13, "百搭": 13, "IP主美": 11})

    def test_sample_images_theta_first_when_present(self):
        for u in LIBRARY["core_units"]:
            imgs = u.get("sample_images") or []
            if any("thetacursed" in x for x in imgs):
                self.assertIn("thetacursed", imgs[0], u["tag"])


class TestSearchBench(unittest.TestCase):
    def test_underscore_form(self):
        self.assertEqual(search("yoneyama_mai"), ["@yoneyama mai"])

    def test_unescaped_paren_form(self):
        self.assertEqual(search("@zun (artist)"), [r"@zun \(artist\)"])

    def test_ip_style_tag_findable(self):
        # @rj carries ip_id=genshin impact (80% of Danbooru posts), so both hitatis
        self.assertEqual(search("genshin"), [r"@rj \(lingshih10\)", "genshin impact"])

    def test_case_insensitive(self):
        self.assertEqual(search("@WLop"), ["@wlop"])

    def test_no_duplicate_alias_hit(self):
        self.assertEqual(search("necojishi"), ["@necojishi"])

    def test_token_order_free(self):
        self.assertEqual(search("mai yoneyama"), ["@yoneyama mai"])

    def test_name_plus_dimension(self):
        self.assertEqual(search("yoneyama 赛璐璐平涂"), ["@yoneyama mai"])

    def test_fingerprint_fragment(self):
        self.assertEqual(search("wlop 厚涂"), ["@wlop"])

    def test_missing_char_fuzzy(self):
        self.assertIn("arknights", search("明日舟"))
        self.assertEqual(search("yoneyma"), ["@yoneyama mai"])

    def test_dimension_word_hits(self):
        self.assertIn("@yoneyama mai", search("赛璐璐平涂"))

    def test_head_mark_token(self):
        expect = {t for t, e in HEAD_MARKS.items() if "顶流" in e["marks"]}
        self.assertEqual(set(search("顶流")), expect)

    def test_layer_code_search(self):
        def layer_tags(layer):
            return {u["tag"] for u in LIBRARY["core_units"] if u["prompt_layer"] == layer}
        self.assertEqual(set(search("T6")), layer_tags("T6"))
        self.assertEqual(set(search("T7")), layer_tags("T7"))
        # T5 hits = the T5 layer plus retro artstyle, whose fingerprint literally
        # mentions "T5 的 City Pop" (substring hit on the code token).
        self.assertEqual(set(search("T5")), layer_tags("T5") | {"retro artstyle"})
        self.assertIn("80s city pop aesthetic", search("city pop"))

    def test_prompt_pack_searchable(self):
        self.assertIn("80s city pop aesthetic", search("cassette retro"))
        self.assertIn("vaporwave", search("vaporwave"))


class TestUIContract(unittest.TestCase):
    def test_sort_overview_and_source_state_are_built(self):
        html = (ROOT / "anima_style_library.html").read_text(encoding="utf-8")
        for element_id in ("sortby", "sortdir", "shuffle", "overview", "overviewgrid", "overviewnote"):
            self.assertIn(f'id="{element_id}"', html, element_id)
        self.assertNotIn('id="overviewall"', html)
        self.assertNotIn('id="overviewclear"', html)
        self.assertNotIn('id="layers"', html)
        self.assertIn('params.has("sources")', html)
        self.assertIn('if(S.sort!=="name")p.set("sort",S.sort)', html)
        self.assertIn('if(S.layer && u.prompt_layer!==S.layer)', html)
        self.assertIn('S.layer=S.layer===value?"":value', html)
        self.assertIn('<span class="sr-only">风格指纹： </span>', html)
        self.assertNotIn('<span class="lab2">风格指纹 · </span>', html)
        self.assertNotIn('已选 1/4', html)
        self.assertIn('controls-row', html)
        self.assertIn('固定提示词/场景', html)
        self.assertIn('id="displaypanel"', html)
        self.assertIn('id="copyesc"', html)
        self.assertIn('<option value="volume">Theta 快照帖数</option>', html)
        self.assertIn('图例：卡片数字 = Theta 快照 post_count（非实际训练帖数）', html)
        self.assertIn('图例：卡片数字 = 上游 Unique（Theta 快照 uniqueness_score，CLIP+KNN 风格独特性，非帖数/质量）', html)
        # 轻量标注只在按体积/独特性排序时出现，且只取当前排序键；缺失用 — 而非 0；风格层留空
        self.assertIn('function metricBadge(u)', html)
        self.assertIn('const key = S.sort==="volume" ? "volume_raw" : S.sort==="unique" ? "uniqueness_raw" : null', html)
        self.assertIn('if(u.prompt_layer!=="artist") return ""', html)
        self.assertIn('v===null?"—"', html)
        self.assertIn('+metricBadge(u)+', html)
        self.assertNotIn('<span class="mval"', html)
        self.assertNotIn('训练量低', html)
        self.assertNotIn('<option value="volume">训练帖数</option>', html)
        self.assertIn('非实际训练帖数', html)
        self.assertIn('function resetFilters()', html)
        self.assertIn('document.getElementById("clear").onclick=resetFilters', html)
        self.assertNotIn('location.search=""', html)
        self.assertIn('randomRank', html)


class TestBudgets(unittest.TestCase):
    def test_html_size_budget(self):
        size = (ROOT / "anima_style_library.html").stat().st_size
        # 2026-12-29: independent sort + layer overview add 8,532 raw bytes;
        # the P0 browser/gzip budget review sets a 570KB raw ceiling.
        self.assertLess(size, 570_000, f"HTML payload grew to {size} bytes (budget 570KB)")

    def test_html_gzip_size_budget(self):
        raw = (ROOT / "anima_style_library.html").read_bytes()
        size = len(gzip.compress(raw, compresslevel=9, mtime=0))
        # The same P0 UI batch adds only ~2.2KB after gzip compression.
        self.assertLess(size, 100_000, f"gzip HTML payload grew to {size} bytes (budget 100KB)")

    def test_prompt_pack_head_first(self):
        for u in LIBRARY["core_units"]:
            pack = u.get("prompt_pack")
            if pack:
                self.assertEqual(u["prompt_layer"], "T5", u["tag"])
                self.assertEqual(pack.split(",")[0].strip(), u["tag"], u["tag"])

    def test_no_identical_fingerprints(self):
        fps = [u.get("style_fingerprint_zh") for u in LIBRARY["core_units"] if u.get("style_fingerprint_zh")]
        self.assertEqual(len(fps), len(set(fps)), "duplicate fingerprint across units")

    def test_every_artist_has_image(self):
        # Deletion audit 2026-12-28: zero-image artists must stay zero (validator
        # also forces images_pending=true, currently 0 artists carry it).
        for u in LIBRARY["core_units"]:
            if u["type"] == "artist":
                self.assertTrue(u.get("sample_images"), u["tag"])

    def test_no_dead_fields_in_master(self):
        for u in LIBRARY["core_units"]:
            self.assertFalse(validate.DEAD_UNIT_FIELDS & set(u), u["tag"])
            self.assertNotIn("**", u.get("style_fingerprint_zh") or "", u["tag"])


if __name__ == "__main__":
    unittest.main()
