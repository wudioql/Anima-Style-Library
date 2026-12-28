#!/usr/bin/env python3
"""Semantic + synchronization checks for artists.json schema v0.4.

Default mode is read-only: it checks field vocabularies, cross-references,
derived-file sync (HTML + dimension coverage regenerated in memory) and the
manifest. ``--rebuild`` rewrites the derived files (HTML, coverage doc,
manifest) and re-checks. No historical archive is ever rewritten.

Semantic rules enforced (audit plan B; the v0.3 validator only checked sync):
- tier/prompt_layer/dimension vocabularies and their consistency (category/family_tags abolished in Plan B; prompt_layer + ip_id carry the semantics)
- aliases: no self-reference, no cross-unit tag, no duplicates
- ip_id must exist in ip_registry; registry ids unique
- zero-image artists must carry images_pending=true (data-driven, no hardcode)
- head_marks (data/head_marks.json): artist-only light marks, vocab-checked, reason required
- no dead v0.3 fields; fingerprints contain no markdown '**'
"""
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "manifest.json"
HASHED_FILES = [
    "artists.json",
    "anima_style_library.html",
    "docs/dimension_coverage.md",
    "data/deferred_candidates_archive.json",
    "data/tier_manual_overrides.json",
    "data/head_marks.json",
]
DEAD_UNIT_FIELDS = {"quality_tier", "volume_tier", "uniqueness_score_tier", "render_tier",
                    "render_notes", "best_for", "verified", "trust_basis", "trust_note",
                    "quality", "ip_name", "ip_display", "ip_key", "ip_zh", "ip_en", "category", "family_tags"}
DEAD_TOP_FIELDS = {"dimension_counts", "trust_model", "quality_tiers"}
TIERS = {"T0", "T1", "T2", "T3"}
TIER_RANK = {"T0": 0, "T1": 1, "T2": 2, "T3": 3}
HEAD_MARK_VOCAB = {"顶流", "百搭", "IP主美"}

def formula_tier(u):
    """Usage tier from theta volume (docs/fingerprint_guide.md §3, scheme A)."""
    v = u.get("volume_raw")
    if v is None:
        return "T3"
    if v >= 2500 and (u.get("uniqueness_raw") or 0) > 3.77:
        return "T0"
    if v >= 1500:
        return "T1"
    if v >= 800:
        return "T2"
    return "T3"

def load_tier_overrides():
    data = load("data/tier_manual_overrides.json")
    ov = data.get("overrides")
    require(isinstance(ov, dict), "tier_manual_overrides.json: overrides must be an object")
    return ov

def load_head_marks():
    data = load("data/head_marks.json")
    marks = data.get("marks")
    require(isinstance(marks, dict), "head_marks.json: marks must be an object")
    return marks

def validate_head_marks(marks, artist_tags):
    """Head light marks (data/head_marks.json): artist-only, vocab, reason required."""
    for tag, entry in marks.items():
        require(tag in artist_tags, f"head_marks: unknown/non-artist tag {tag!r}")
        require(isinstance(entry, dict), f"{tag}: invalid head_marks entry")
        ms = entry.get("marks")
        require(isinstance(ms, list) and ms, f"{tag}: head_marks.marks must be a nonempty list")
        require(len(ms) == len(set(ms)), f"{tag}: duplicate head mark")
        for m in ms:
            require(m in HEAD_MARK_VOCAB, f"{tag}: head mark {m!r} not in {sorted(HEAD_MARK_VOCAB)}")
        require(isinstance(entry.get("reason"), str) and entry["reason"].strip(),
                f"{tag}: invalid head_marks entry (need marks + reason)")

def expected_tier(u, overrides):
    f = formula_tier(u)
    o = overrides.get(u["tag"])
    if o is None:
        return f
    require(isinstance(o, dict) and o.get("tier") in TIERS
            and isinstance(o.get("reason"), str) and o["reason"].strip(),
            f"{u['tag']}: invalid tier override entry (need tier + reason)")
    require(TIER_RANK[o["tier"]] < TIER_RANK[f],
            f"{u['tag']}: tier override {o['tier']!r} is not an uplift over formula {f!r} (obsolete override; remove it)")
    return o["tier"]
ALLOWED_IMAGE_HOSTS = {"cdn.mooshieblob.com", "assets.thetacursed.com", "blobs.animadex.net"}
AXES = ("medium", "tone", "subject")


class ValidationError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ValidationError(message)


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def write_json(path, value):
    (ROOT / path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_builder():
    spec = importlib.util.spec_from_file_location("build_html", ROOT / "scripts/build_html.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def library_stats(library):
    units = library["core_units"]
    return {
        "coreUnits": len(units),
        "artists": sum(1 for u in units if u["type"] == "artist"),
        "styles": sum(1 for u in units if u["type"] == "style"),
        "deferredArchived": library["deferred_archive"]["count"],
        "artistImages": sum(len(u.get("sample_images") or []) for u in units if u["type"] == "artist"),
        "imagesPending": sum(1 for u in units if u.get("images_pending")),
        "ipRegistrySize": len(library.get("ip_registry", [])),
        "layerCounts": dict(Counter(u["prompt_layer"] for u in units)),
        "tierCounts": dict(Counter(u["tier"] for u in units if u["type"] == "artist")),
    }


def manifest_value(library):
    return {
        "schemaVersion": 2,
        "counts": library_stats(library),
        "files": {name: sha(name) for name in HASHED_FILES},
    }


def validate_deferred_archive(library):
    meta = library["deferred_archive"]
    archive = load(meta["path"])
    items = archive.get("items")
    require(isinstance(items, list), "deferred archive items must be a list")
    require(archive.get("count") == len(items) == meta["count"], "deferred archive count mismatch")
    for item in items:
        require(isinstance(item, dict) and isinstance(item.get("tag"), str), "invalid archived deferred tag")
        require(isinstance(item.get("status"), str), f"archived deferred status missing: {item.get('tag')}")



def validate_data(library):
    require(isinstance(library, dict), "artists.json must be an object")
    require(library.get("version") == "0.4", f"expected schema 0.4, got {library.get('version')}")
    for f in DEAD_TOP_FIELDS:
        require(f not in library, f"dead top-level field present (derived or removed in v0.4): {f}")
    units = library.get("core_units")
    require(isinstance(units, list) and units, "core_units must be a non-empty list")
    vocab = library.get("dimensions") or {}
    for axis in AXES:
        require(isinstance(vocab.get(axis), list) and vocab[axis], f"dimensions.{axis} vocab missing")

    registry = library.get("ip_registry")
    require(isinstance(registry, list) and registry, "ip_registry missing")
    reg_ids = [e.get("id") for e in registry]
    require(len(reg_ids) == len(set(reg_ids)), "duplicate ip_registry id")
    for e in registry:
        require(all(isinstance(e.get(k), str) and e[k] for k in ("id", "display")), f"invalid ip_registry entry: {e}")

    overrides = load_tier_overrides()
    tags = [u.get("tag") for u in units]
    require(all(isinstance(t, str) and t for t in tags), "unit tag must be a nonempty string")
    require(len(tags) == len(set(tags)), "duplicate core unit tag")
    tag_set = set(tags)
    artist_tags = {u["tag"] for u in units if u.get("type") == "artist"}
    for otag in overrides:
        require(otag in artist_tags, f"tier override for unknown/non-artist tag {otag!r}")
    validate_head_marks(load_head_marks(), artist_tags)

    for u in units:
        tag = u["tag"]
        dead = DEAD_UNIT_FIELDS & set(u)
        # style scalar `medium` is dead too; artist units never had it.
        require(not dead, f"{tag}: dead v0.3 field(s) present: {sorted(dead)}")
        require("medium" not in u, f"{tag}: dead style scalar field 'medium' present; use dimensions")
        require(u.get("type") in {"artist", "style"}, f"{tag}: invalid type {u.get('type')!r}")
        if u["type"] == "artist":
            require(u.get("tier") in TIERS, f"{tag}: tier {u.get('tier')!r} not in {sorted(TIERS)}")
            exp = expected_tier(u, overrides)
            require(u.get("tier") == exp, f"{tag}: tier {u.get('tier')!r} != formula/override expected {exp!r} (docs/fingerprint_guide.md)")
            require(u.get("prompt_layer") == "artist", f"{tag}: artist prompt_layer must be 'artist'")
        else:
            require("tier" not in u, f"{tag}: style units must not carry tier (usage tiers are artist-only)")
            require(u.get("prompt_layer") in {"T5", "T6", "T7"},
                    f"{tag}: style prompt_layer {u.get('prompt_layer')!r} invalid")
        if "prompt_pack" in u:
            require(u["prompt_layer"] == "T5", f"{tag}: prompt_pack only on T5 units (2026-12-28)")
            require(isinstance(u["prompt_pack"], str) and u["prompt_pack"].strip(),
                    f"{tag}: prompt_pack must be a nonempty string")
            require(u["prompt_pack"].split(",")[0].strip() == u["tag"],
                    f"{tag}: prompt_pack must start with the tag (head phrase)")
        aliases = u.get("aliases", [])
        require(isinstance(aliases, list) and all(isinstance(a, str) for a in aliases), f"{tag}: aliases must be strings")
        require(len(aliases) == len(set(aliases)), f"{tag}: duplicate alias")
        for a in aliases:
            require(a != tag, f"{tag}: alias references itself")
            require(a not in tag_set, f"{tag}: alias {a!r} is another unit's tag (cross-unit alias)")
        fp = u.get("style_fingerprint_zh") or ""
        require("**" not in fp, f"{tag}: fingerprint contains markdown '**' (strip at migration/source)")
        require(not (u.get("name_zh") or "").endswith("\\"), f"{tag}: name_zh ends with stray backslash")
        dims = u.get("dimensions") or {}
        require(set(dims) == set(AXES), f"{tag}: dimensions keys must be {AXES}, got {sorted(dims)}")
        for axis in AXES:
            vals = dims[axis]
            require(isinstance(vals, list) and all(isinstance(v, str) for v in vals), f"{tag}: dimensions.{axis} invalid")
            require(len(vals) == len(set(vals)), f"{tag}: duplicate value in dimensions.{axis}")
            for v in vals:
                require(v in vocab[axis], f"{tag}: dimensions.{axis} value {v!r} not in vocabulary")
        if u.get("ip_id") is not None:
            require(u["ip_id"] in reg_ids, f"{tag}: ip_id {u['ip_id']!r} not in ip_registry")
        images = u.get("sample_images") or []
        require(isinstance(images, list) and all(isinstance(x, str) and x for x in images), f"{tag}: invalid sample_images")
        for url in images:
            require(urlparse(url).hostname in ALLOWED_IMAGE_HOSTS, f"{tag}: unexpected image host in {url}")
        if u["type"] == "artist" and not images:
            require(u.get("images_pending") is True, f"{tag}: zero-image artist must set images_pending=true")
        if u.get("images_pending"):
            require(u["type"] == "artist" and not images, f"{tag}: images_pending set but unit has images or is style")
        for f in ("volume_raw", "uniqueness_raw"):
            if u.get(f) is not None:
                require(isinstance(u[f], (int, float)), f"{tag}: {f} must be numeric")
    validate_deferred_archive(library)
    return library_stats(library)


def validate_derived(library, builder):
    expected_html = builder.build_html_text(library)
    actual_html = (ROOT / "anima_style_library.html").read_text(encoding="utf-8")
    require(actual_html == expected_html, "anima_style_library.html is stale; run --rebuild")
    expected_cov = builder.coverage_markdown(library)
    actual_cov = (ROOT / "docs/dimension_coverage.md").read_text(encoding="utf-8")
    require(actual_cov == expected_cov, "docs/dimension_coverage.md is stale; run --rebuild")


def validate_manifest(library):
    require(MANIFEST.is_file(), "manifest.json missing; run scripts/validate_library.py --rebuild")
    actual = load("manifest.json")
    expected = manifest_value(library)
    require(actual.get("schemaVersion") == expected["schemaVersion"], "manifest schemaVersion mismatch; run --rebuild")
    require(actual.get("counts") == expected["counts"], "manifest counts are stale; run --rebuild")
    require(actual.get("files") == expected["files"], "manifest file hashes are stale; run --rebuild")


def main():
    builder = load_builder()
    if "--rebuild" in sys.argv[1:]:
        library = load("artists.json")
        (ROOT / "anima_style_library.html").write_text(builder.build_html_text(library), encoding="utf-8")
        (ROOT / "docs/dimension_coverage.md").write_text(builder.coverage_markdown(library), encoding="utf-8")
        write_json("manifest.json", manifest_value(library))
        print("rebuild: HTML, dimension coverage, manifest rewritten")
    library = load("artists.json")
    stats = validate_data(library)
    validate_derived(library, builder)
    validate_manifest(library)
    print(f"OK: {stats['coreUnits']} core ({stats['artists']} artist + {stats['styles']} style), "
          f"{stats['deferredArchived']} archived, {stats['artistImages']} artist images, "
          f"{stats['imagesPending']} images_pending, {stats['ipRegistrySize']} IPs")
    print(f"OK: layers {stats['layerCounts']}")
    print(f"OK: semantic checks passed; derived HTML/coverage in sync; manifest synchronized ({len(HASHED_FILES)} hashes)")


if __name__ == "__main__":
    try:
        main()
    except ValidationError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
