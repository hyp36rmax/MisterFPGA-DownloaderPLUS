"""Reviewed supplemental sources; private staging never grants publication rights."""
import copy
import hashlib
import os
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit, unquote

from tools.common.database import ValidationError, canonical_json, digest, fetch, parse_json
from tools.common.repository import require, safe_path
from tools.common.arcade_systems import ROOT, AssemblyPolicy, empty_database, publish_assembly

APPROVED = {
    "cave-cv1000": ("managed", "hybrid", "CAVE CV1000", "ikacore_CV1k", "ika-musume/ikacore_CV1k"),
    "kaneko-super-nova-system": ("reserve", "assets", "KANEKO SUPER NOVA SYSTEM", "Arcade-SKNS", "srg320/Arcade-SKNS_MiSTer"),
}
ASSETS_REPOSITORY = "hyp36rmax/MisterFPGA-DownloaderPLUS-Assets"
PUBLIC_ASSETS_PREFIX = "https://github.com/hyp36rmax/MisterFPGA-DownloaderPLUS/releases/download/arcade-assets-"


def validate_config(config):
    require(set(config) == {"name", "display_name", "source_mode", "classification", "source_policy", "authority", "derived_db_id", "policy_version", "target_folder", "include_required_cores", "collection_scope", "asset_directory", "core_reference", "expected_primary_mras", "expected_alternatives", "include_in_arcade_systems_complete", "provenance"}, "Unknown asset configuration fields")
    require(config.get("name") in APPROVED, "Unapproved asset system")
    state, policy, label, core, authority = APPROVED[config["name"]]
    asset_directories = {"arcade-systems/" + config["name"]}
    if config["name"] == "cave-cv1000":asset_directories.add("arcade-systems/cave-cv1000/mra")
    require((config.get("classification"), config.get("source_policy"), config.get("display_name"),
             config.get("core_reference"), config.get("authority")) == (state, policy, label, core, authority),
            "Asset source/classification approval differs")
    require(config.get("source_mode") == "asset-backed" and config.get("policy_version") == 1
            and config.get("collection_scope") == "excluded" and config.get("include_required_cores") is True
            and config.get("include_in_arcade_systems_complete") is True
            and config.get("target_folder") == "_Arcade Systems/_" + label
            and config.get("derived_db_id") == "hyp36rmax/MisterFPGA-DownloaderPLUS/" + config["name"]
            and config.get("asset_directory") in asset_directories, "Invalid asset module boundary")
    manifest = config.get("provenance", {})
    require(manifest.get("version") == 2 and manifest.get("classification") == state
            and manifest.get("source_policy") == policy and manifest.get("repository") == "https://github.com/" + authority
            and re.fullmatch(r"[0-9a-f]{40}", manifest.get("commit", "")), "Invalid asset provenance")
    require(config.get("expected_primary_mras") == manifest.get("primary_mra_count")
            and config.get("expected_alternatives") == manifest.get("alternative_mra_count"), "Asset count contract differs")


def checked_path(directory, relative):
    safe_path(relative)
    directory = Path(directory).resolve()
    target = (directory / relative).resolve()
    require(target.is_relative_to(directory) and not (directory / relative).is_symlink(), "Asset escapes staging directory")
    return target


def mra_identity(payload):
    require(not re.search(br"<!\s*(?:DOCTYPE|ENTITY)", payload, re.I), "Unsafe asset XML")
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as exc:
        raise ValidationError("Invalid asset MRA XML") from exc
    require(root.tag == "misterromdescription", "Unknown asset XML root")
    core = root.findtext("rbf", "").strip()
    game = root.findtext("setname", "").strip()
    require(bool(core) and bool(game), "Ambiguous MRA identity requires review")
    def node(element):
        return [element.tag, sorted(element.attrib.items()), (element.text or "").strip(),
                [node(child) for child in element]]
    # Keep ROM order, patches, core, setname, controls, DIP/configuration and all
    # unknown elements. Only descriptive display/attribution fields are ignored.
    semantic = [node(child) for child in root if child.tag not in
                {"name", "title", "description", "about", "year", "manufacturer", "category"}]
    return core, game, digest(canonical_json(semantic))


def main_first(main, supplemental):
    """Choose verified Main records first and report every suppressed supplement.

    Records carry path/payload plus original URL/metadata, which are never rewritten.
    Different runtime configurations remain distinct even for the same game.
    """
    selected = []
    destinations = {}
    hashes = {}
    semantics = {}
    suppressions = []
    for origin, records in (("main", main), ("assets", supplemental)):
        for entry in sorted(records, key=lambda record: record["path"]):
            safe_path(entry["path"])
            core, game, semantic = mra_identity(entry["payload"])
            checksum = digest(entry["payload"])
            key = entry["path"].casefold()
            prior = destinations.get(key) or hashes.get(checksum) or semantics.get(semantic)
            if prior is not None:
                require(origin == "assets" and prior["origin"] == "main", "Conflicting asset/Main inventory requires review")
                reason = "destination" if key in destinations else "checksum" if checksum in hashes else "equivalent-runtime"
                suppressions.append({"supplement": entry["path"], "selected": prior["path"], "reason": reason})
                continue
            item = {**entry, "origin": origin}
            selected.append(item)
            destinations[key] = item
            hashes[checksum] = item
            semantics[semantic] = item
    return selected, suppressions


def inspect_local(config, assets_directory, *, payload_reader=None):
    validate_config(config)
    directory = checked_path(assets_directory, config["asset_directory"]) if assets_directory is not None else None
    manifest = parse_json((directory / "source.json").read_bytes()) if directory else config["provenance"]
    require(manifest == config["provenance"], "Private provenance differs from reviewed configuration")
    require(directory is not None or payload_reader is not None, "Missing verified payload source")
    records = []
    seen = set()
    for entry in manifest["files"]:
        path = entry["path"]
        require(path.casefold() not in seen, "Duplicate staged asset path")
        seen.add(path.casefold())
        payload = checked_path(directory, path).read_bytes() if directory else payload_reader(path)
        require(len(payload) == entry["size"] and digest(payload) == entry["sha256"]
                and hashlib.md5(payload).hexdigest() == entry["md5"]
                and hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest() == entry["git_blob_sha1"],
                "Staged asset checksum mismatch: " + path)
        require(path.endswith((".mra", ".rbf")), "Unsupported staged payload type")
        if path.endswith(".rbf"):
            require(config["source_policy"] == "assets" and path == "core/Arcade-SKNS_20260918.rbf", "Supplemental CV1000 core forbidden")
        else:
            require(mra_identity(payload)[:2] == (config["core_reference"], entry["setname"]), "Asset core/game identity mismatch")
            require(entry["category"] == ("alternative" if path.startswith("_alternatives/") else "primary"), "Asset hierarchy/category mismatch")
        records.append({**entry, "payload": payload})
    counts = {kind: sum(entry["category"] == kind for entry in records) for kind in ("primary", "alternative", "core")}
    require(counts == {"primary": config["expected_primary_mras"], "alternative": config["expected_alternatives"],
                      "core": int(config["source_policy"] == "assets")}, "Staged asset inventory changed")
    if directory:
        actual = {str(p.relative_to(directory)).replace(os.sep, "/").casefold() for p in directory.rglob("*")
                  if p.is_file() and p.name not in {"README.md", "source.json", ".gitkeep", "LICENSE", "NOTICE", "COPYING"}}
        require(actual == seen, "Unmanifested staged payloads")
    selected, suppressions = main_first([], [entry for entry in records if entry["category"] != "core"])
    return records, {"module": config["name"], "classification": config["classification"],
                     "source_policy": config["source_policy"], "primary_mras": counts["primary"],
                     "alternatives": counts["alternative"], "staged_cores": counts["core"],
                     "main_mras": 0, "suppressions": suppressions, "ambiguous_matches": 0,
                     "payload_hashes_verified": len(records), "hardware_uat": "outstanding",
                     "maintainer_reported_testing": config["provenance"]["compatibility"].get("maintainer_reported_testing", False),
                     "publication_ready": publication_ready(config, records)}


def publication_ready(config, records):
    review = config["provenance"].get("redistribution", {})
    return (review.get("status") == "authorized" and bool(review.get("reviewed_by"))
            and all(entry.get("redistribution_eligible") is True and public_asset_url(entry.get("public_url"))
                    and isinstance(entry.get("license"), str) and entry["license"] and "pending" not in entry["license"].lower() for entry in records))


def inspect_public(config, fetcher=fetch):
    """Replay the approved manifest against anonymous public payloads."""
    validate_config(config)
    require(publication_ready(config, config["provenance"]["files"]), "Asset publication blocked: redistribution review/public URLs incomplete")
    urls = {entry["path"]: entry["public_url"] for entry in config["provenance"]["files"]}
    return inspect_local(config, None, payload_reader=lambda path: fetcher(urls[path]))


def public_asset_url(url):
    if not isinstance(url, str) or not url.startswith(PUBLIC_ASSETS_PREFIX):
        return False
    parsed = urlsplit(url)
    return (parsed.scheme == "https" and parsed.netloc == "github.com" and not parsed.query
            and not parsed.fragment and not any(c.isspace() for c in url) and "/" in url[len(PUBLIC_ASSETS_PREFIX):]
            and not any(ord(c) < 32 or ord(c) == 127 for c in unquote(parsed.path))
            and all(part not in {".", ".."} for part in unquote(parsed.path).split("/")))


def verify_public_records(config, records, fetcher=fetch):
    require([{k: v for k, v in entry.items() if k != "payload"} for entry in records] == config["provenance"]["files"], "Asset records differ from reviewed provenance")
    require(publication_ready(config, records), "Asset publication blocked: redistribution review/public URLs incomplete")
    for entry in records:
        payload = entry.get("payload")
        if payload is not None:
            require(len(payload) == entry["size"] and digest(payload) == entry["sha256"] and hashlib.md5(payload).hexdigest() == entry["md5"], "Asset payload differs from reviewed provenance")
        if fetcher is not None:
            public = fetcher(entry["public_url"])
            require(len(public) == entry["size"] and digest(public) == entry["sha256"], "Public asset bytes differ: " + entry["path"])
    review = config["provenance"]["redistribution"]
    for document in review.get("documents", []) + ([review["source_archive"]] if "source_archive" in review else []):
        require(public_asset_url(document.get("url")) and type(document.get("size")) is int and document["size"] > 0
                and re.fullmatch("[0-9a-f]{64}", document.get("sha256", "")) and re.fullmatch("[0-9a-f]{32}", document.get("md5", "")), "Invalid compliance document")
        if fetcher is not None:
            data = fetcher(document["url"])
            require(len(data) == document["size"] and digest(data) == document["sha256"]
                    and hashlib.md5(data).hexdigest() == document["md5"], "Public compliance document differs")
    if config["source_policy"] == "assets":
        review = config["provenance"]["redistribution"]
        require(review.get("corresponding_source") == config["provenance"]["repository"] + "/tree/" + config["provenance"]["commit"]
                and isinstance(review.get("notices"), list) and bool(review["notices"]), "Corresponding source/notices review incomplete")


def generate(config, records, core_payload=None, main_records=(), fetcher=fetch):
    validate_config(config)
    require(not main_records, "New Main inventory requires reviewed selection and tag reconciliation before activation")
    # This gate always runs, including offline or custom-output builds. There is
    # no allow-unreviewed flag and no placeholder URL in a Downloader database.
    verify_public_records(config, records, fetcher)
    expected_counts = {"primary": config["expected_primary_mras"], "alternative": config["expected_alternatives"], "core": int(config["source_policy"] == "assets")}
    require({kind: sum(entry["category"] == kind for entry in records) for kind in expected_counts} == expected_counts, "Reviewed asset counts differ")
    for entry in records:
        if entry["category"] != "core":
            require(mra_identity(entry["payload"])[:2] == (config["core_reference"], entry["setname"]), "Reviewed MRA identity differs")
    database = empty_database(config)
    selected, suppressions = main_first(main_records, [entry for entry in records if entry["category"] != "core"])
    root = "_Arcade/" + config["target_folder"]
    for entry in selected:
        path = root + "/" + entry["path"]
        database["files"][path] = {"hash": hashlib.md5(entry["payload"]).hexdigest(), "size": len(entry["payload"]),
                                    "tags": [], "url": entry["url"] if entry["origin"] == "main" else entry["public_url"]}
    if config["source_policy"] == "hybrid":
        core = config["provenance"]["core"]
        expected = "https://raw.githubusercontent.com/" + config["authority"] + "/" + config["provenance"]["commit"] + "/" + core["path"]
        require(core["url"] == expected and re.fullmatch(r"releases/ikacore_CV1k_\d{8}\.rbf", core["path"]), "Unapproved CV1000 core source")
        payload = fetcher(expected) if core_payload is None and fetcher is not None else core_payload
        if payload is not None:
            require(len(payload) == core["size"] and digest(payload) == core["sha256"] and hashlib.md5(payload).hexdigest() == core["md5"], "CV1000 core integrity mismatch")
        require(re.fullmatch("[0-9a-f]{32}", core.get("md5", "")), "Missing reviewed core hash")
        path = "_Arcade/cores/" + Path(core["path"]).name
        database["files"][path] = {"hash": core["md5"], "size": core["size"], "tags": [], "url": expected}
    else:
        core = next(entry for entry in records if entry["category"] == "core")
        require(config["provenance"]["core_install_path"] == "_Arcade/cores/Arcade-SKNS.rbf", "Incorrect SKNS loader filename")
        database["files"]["_Arcade/cores/Arcade-SKNS.rbf"] = {"hash": core["md5"], "size": core["size"], "tags": [], "url": core["public_url"]}
    for document in config["provenance"]["redistribution"].get("documents", []):
        require(document["destination_name"] == "_LICENSE.txt", "Unexpected managed compliance destination")
        path = root + "/" + document["destination_name"]
        require(path not in database["files"], "Compliance file destination collision")
        database["files"][path] = {"hash": document["md5"], "size": document["size"], "tags": [], "url": document["url"]}
    for path in database["files"]:
        for index in range(1, len(path.split("/"))):
            database["folders"]["/".join(path.split("/")[:index])] = {"tags": []}
    AssemblyPolicy().validate_schema(database, config)
    return database, {"state": config["classification"], "source_policy": config["source_policy"],
                      "primary_mras": sum(p.endswith(".mra") and "/_alternatives/" not in p for p in database["files"]),
                      "alternatives": sum(p.endswith(".mra") and "/_alternatives/" in p for p in database["files"]),
                      "current_cores": 1, "suppressions": suppressions, "hardware_uat": "outstanding"}


def activation_registry(configs, current):
    """Prepare the existing registry shape; never mutate current state."""
    result = copy.deepcopy(current)
    reserve = result["modules"]["arcade-systems-reserve"]
    for config in configs:
        validate_config(config)
        destination = "_Arcade/" + config["target_folder"]
        entry = {"authority": config["authority"], "management_state": config["classification"],
            "include_in_arcade_systems_complete": True, "destination_roots": [destination], "include_required_cores": True}
        if destination in reserve["destination_roots"]:
            reserve["destination_roots"].remove(destination)
        else:
            require(result["modules"].get(config["name"]) == entry, "Guidance owner changed; review migration")
        result["modules"][config["name"]] = entry
    return result


def main_coverage_guard(config, fetcher=fetch):
    """Hold new Main coverage for a full inventory audit, never ignore it.

    Current approved Main inventory is empty for both systems. Source graduation
    requires reviewed core/MRA/configuration equivalence, not a count heuristic.
    """
    from tools.common.database import unpack
    database = unpack(fetcher("https://raw.githubusercontent.com/MiSTer-devel/Distribution_MiSTer/main/db.json.zip"))
    terms = ("cv1000", "cv1k", "ikacore") if config["name"] == "cave-cv1000" else ("skns", "supernova")
    def matches(value):
        return any(term in re.sub("[^a-z0-9]", "", value.lower()) for term in terms)
    require(not any(matches(path) for path in database.get("files", {}))
            and not any(matches(term) for term in database.get("tag_dictionary", {})),
            "Main coverage introduced; audit selection, suppression and graduation before building")


def snapshot_records(records):
    import base64
    return [{**{k: v for k, v in entry.items() if k != "payload"},
             **({"mra_base64": base64.b64encode(entry["payload"]).decode("ascii")} if entry["path"].endswith(".mra") else {})}
            for entry in records]


def replay_records(snapshot):
    import base64
    result = []
    for entry in snapshot:
        item = {k: v for k, v in entry.items() if k != "mra_base64"}
        if entry["path"].endswith(".mra"):
            item["payload"] = base64.b64decode(entry["mra_base64"], validate=True)
        result.append(item)
    return result


def build(config, output_root=None, source_cache=None):
    # Approved releases are public and immutable. Scheduled builds and users do
    # not need private repository credentials after publication.
    cache = {} if source_cache is None else source_cache
    def cached_fetch(url):
        key = ("approved-asset-download", url)
        if key not in cache:cache[key] = fetch(url)
        return cache[key]
    directory = os.environ.get("DOWNLOADERPLUS_ASSETS_DIRECTORY")
    plan = parse_json((ROOT / "data/asset-module-review.json").read_bytes())
    revision = plan["assets_revision"]
    if directory:
        actual = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=directory, text=True).strip()
        require(actual == revision, "Private asset revision differs from reviewed pin")
        records, report = inspect_local(config, directory)
    else:
        records, report = inspect_public(config, cached_fetch)
    main_coverage_guard(config, cached_fetch)
    database, generated = generate(config, records, fetcher=cached_fetch)
    return publish_assembly(config, database, {"source_mode": "asset-backed", "assets_revision": revision, "asset_snapshot": snapshot_records(records),
        "source_semantic_sha256": digest(canonical_json({"assets_revision": revision, "provenance": config["provenance"]}))},
                            {**report, **generated}, output_root=output_root)
