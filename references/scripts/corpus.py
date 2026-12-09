#!/usr/bin/env python3
"""Hydrate pinned references or check their availability without a network."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path, PurePosixPath
from posixpath import relpath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from zipfile import BadZipFile, ZipFile
from urllib.parse import quote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parent
HYDRATED_KINDS = {"archive", "errata", "file", "fileset", "rustdoc"}
KINDS = HYDRATED_KINDS | {"submodule", "snapshot"}
CATEGORIES = {"standard", "upstream behavior", "tooling", "informative"}
SOURCE_ERRORS = (OSError, KeyError, ValueError, subprocess.CalledProcessError)
HYDRATION_ERRORS = (*SOURCE_ERRORS, tarfile.TarError, BadZipFile)


def relative_path(value):
    path = PurePosixPath(value)
    if path.is_absolute() or value != path.as_posix() or not path.parts or any(
        part in {"..", ".git"} or "\\" in part for part in path.parts
    ):
        raise ValueError(f"unsafe reference path: {value!r}")
    return path


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path):
    with path.open("rb") as contents:
        return hashlib.file_digest(contents, "sha256").hexdigest()


def valid_hash(value, length=64):
    return re.fullmatch(rf"[0-9a-f]{{{length}}}", value or "") is not None


def inventory(source):
    if "inventory" in source:
        hashes = read_json(ROOT / relative_path(source["inventory"]))
        if not hashes or not isinstance(hashes, dict):
            raise ValueError(f"empty or invalid inventory for {source['id']}")
        for path, digest in hashes.items():
            relative_path(path)
            if not valid_hash(digest):
                raise ValueError(f"invalid checksum for {path}")
        return hashes
    return {}


def load_manifest():
    manifest = read_json(ROOT / "manifest.json")
    rows = manifest["sources"]
    if manifest["schema_version"] != 1 or not rows:
        raise ValueError("unsupported or empty manifest")
    sources = {}
    local_paths = set()
    for source in rows:
        key = source["id"]
        kind = source["kind"]
        if key in sources or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
            raise ValueError(f"duplicate or malformed source ID: {key}")
        if kind not in KINDS or source["category"] not in CATEGORIES:
            raise ValueError(f"unknown kind or category for {key}")
        for field in ("canonical_url", "version", "retrieved", "license", "reproduction", "scope"):
            if not isinstance(source[field], str) or not source[field].strip():
                raise ValueError(f"missing {field} for {key}")
        if not source["canonical_url"].startswith("https://"):
            raise ValueError(f"non-HTTPS source URL for {key}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", source["retrieved"]):
            raise ValueError(f"malformed retrieval date for {key}")
        if type(source["required"]) is not bool or source["offline_after_hydration"] is not True:
            raise ValueError(f"inconsistent availability for {key}")
        path = relative_path(source["path"])
        if path in local_paths:
            raise ValueError(f"duplicate source path: {path}")
        local_paths.add(path)
        if kind in {"submodule", "fileset"} or "commit" in source:
            if not valid_hash(source.get("commit"), 40):
                raise ValueError(f"invalid commit for {key}")
        if kind in {"archive", "file"} or "sha256" in source:
            if not valid_hash(source.get("sha256")):
                raise ValueError(f"invalid artifact checksum for {key}")
        if kind == "archive":
            relative_path(source["archive_prefix"])
        if kind in {"archive", "snapshot"} and "sha256" not in source and "inventory" not in source:
            raise ValueError(f"missing snapshot checksums for {key}")
        hashes = inventory(source)
        if kind in {"archive", "errata", "fileset", "rustdoc"} and not hashes:
            raise ValueError(f"missing file inventory for {key}")
        for name in source.get("archive_root_files", []):
            if kind != "archive" or name not in hashes or len(relative_path(name).parts) != 1:
                raise ValueError(f"invalid archive root file {name} for {key}")
        if kind == "fileset":
            fileset_base_url(source)
        for name in source.get("required_entries", []):
            relative_path(name)
        if artifact := source.get("artifact"):
            if artifact not in sources or sources[artifact]["kind"] != "file":
                raise ValueError(f"artifact {artifact} must be listed as a file before {key}")
            if source["required"] and not sources[artifact]["required"]:
                raise ValueError(f"optional artifact {artifact} for required source {key}")
        sources[key] = source
    return sources


def git(*args, cwd=PROJECT):
    return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()


def check_submodule_pin(path, source):
    repo_path = path.relative_to(PROJECT).as_posix()
    config = PROJECT / ".gitmodules"
    expected_stage = f"160000 {source['commit']} 0\t{repo_path}"
    if git("ls-files", "--stage", "--", repo_path) != expected_stage:
        raise ValueError(f"missing/incorrect Git gitlink at {repo_path}")
    key = f"submodule.{repo_path}"
    if git("config", "--file", str(config), "--get", key + ".path") != repo_path:
        raise ValueError(f"incorrect submodule path at {repo_path}")
    if git("config", "--file", str(config), "--get", key + ".url") != source["canonical_url"]:
        raise ValueError(f"incorrect submodule URL at {repo_path}")
    branch = subprocess.run(
        ["git", "config", "--file", str(config), "--get", key + ".branch"],
        stdout=subprocess.DEVNULL, check=False,
    )
    if branch.returncode != 1:
        raise ValueError(f"unexpected submodule branch configuration at {repo_path}")


def check_submodule(path, source):
    check_submodule_pin(path, source)
    repo_path = path.relative_to(PROJECT)
    if not (path / ".git").is_file():
        raise ValueError(f"uninitialized submodule at {repo_path}")
    if git("rev-parse", "HEAD", cwd=path) != source["commit"]:
        raise ValueError(f"unexpected checkout commit at {repo_path}")
    if source.get("full_history") and git("rev-parse", "--is-shallow-repository", cwd=path) != "false":
        raise ValueError(f"shallow checkout at {repo_path}; fetch --unshallow from origin")
    if git("status", "--porcelain", "--untracked-files=no", cwd=path):
        raise ValueError(f"modified tracked submodule files at {repo_path}")


def check_file(path, digest=None):
    if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"missing or empty file {path.relative_to(ROOT)}")
    if digest and digest != sha256(path):
        raise ValueError(f"SHA-256 mismatch for {path.relative_to(ROOT)}")


def check_source(source):
    path = ROOT / source["path"]
    kind = source["kind"]
    if kind == "submodule":
        check_submodule(path, source)
    if kind == "file" or (kind == "snapshot" and "sha256" in source):
        check_file(path, source["sha256"])
    for name, digest in inventory(source).items():
        check_file(path / name, digest)
    for name in source.get("required_entries", []):
        check_file(path / name)
    if "vcs_file" in source:
        vcs = read_json(path / relative_path(source["vcs_file"]))
        if vcs["git"] != {"sha1": source["commit"]} or vcs["path_in_vcs"] != "":
            raise ValueError(f"unexpected packaged Git metadata in {source['id']}")
    if kind == "rustdoc":
        ipv4 = (path / "ipnet/struct.Ipv4Net.html").read_text(encoding="utf-8")
        for method in source["ipv4_methods"]:
            if f'id="method.{method}"' not in ipv4:
                raise ValueError(f"published API missing Ipv4Net::{method}")


def git_blob_sha256(repo, name):
    blob = subprocess.check_output(["git", "-C", repo, "cat-file", "blob", f"HEAD:{name}"])
    return hashlib.sha256(blob).hexdigest()


def compare_ipnet(sources):
    """Check Cargo's packager differences against the actual pinned Git tree."""
    source = sources["ipnet-packaged-source"]
    packaged = ROOT / source["path"]
    repo = ROOT / sources["ipnet-git"]["path"]
    meta = read_json(ROOT / sources["ipnet-release-evidence"]["path"])
    release = meta["registry"]
    if (release["version"], release["sha256"], meta["git_commit"]) != (
        source["version"], sources["ipnet-crate"]["sha256"], source["commit"],
    ):
        raise ValueError("ipnet release evidence and source pins disagree")
    if any(sources[key]["commit"] != source["commit"] for key in (
        "ipnet-git", "ipnet-crate", "ipnet-rustdoc", "ipnet-docs-rs-export",
    )):
        raise ValueError("ipnet source commit pins disagree")
    if meta["docs_rs"]["download_sha256"] != sources["ipnet-docs-rs-export"]["sha256"]:
        raise ValueError("docs.rs release evidence and export pin disagree")
    packed_paths = set(inventory(source))
    git_paths = set(git("ls-tree", "-r", "--name-only", "HEAD", cwd=repo).splitlines())
    comparison = meta["package_comparison"]
    if sorted(packed_paths - git_paths) != comparison["package_only"] or sorted(git_paths - packed_paths) != comparison["repository_only"]:
        raise ValueError("packaged and repository file lists disagree with the release record")
    changes = [
        name for name in sorted(packed_paths & git_paths)
        if sha256(packaged / name) != git_blob_sha256(repo, name)
    ]
    if changes != comparison["different_at_same_path"]:
        raise ValueError("unexpected packaged file differences")
    if sha256(packaged / "Cargo.toml.orig") != git_blob_sha256(repo, "Cargo.toml"):
        raise ValueError("packaged original manifest differs from Git")


def validate(sources):
    required_failures = 0
    available = 0
    for key, source in sources.items():
        try:
            check_source(source)
        except SOURCE_ERRORS as error:
            if source["required"]:
                required_failures += 1
                print(f"MISSING/INVALID REQUIRED {key}: {error}", file=sys.stderr)
            else:
                print(f"MISSING/INVALID OPTIONAL {key}: {error}", file=sys.stderr)
        else:
            available += 1
            print(f"OK {key}")
    if not required_failures:
        compare_ipnet(sources)
    print(f"{available} local source entries validated, {required_failures} required failures")
    return bool(required_failures)


def download(url, output, digest):
    if not url.startswith("https://"):
        raise ValueError(f"non-HTTPS artifact URL: {url}")
    subprocess.run([
        "curl", "--fail", "--silent", "--show-error", "--location", "--proto", "=https",
        "--proto-redir", "=https", "--connect-timeout", "20", "--max-time", "300", "--retry", "2",
        "--output", str(output), "--", url,
    ], check=True)
    check_file(output, digest)


def fileset_base_url(source):
    base = source.get("download_base_url")
    if base is not None:
        url = urlsplit(base)
        if (
            url.scheme != "https" or not url.hostname or url.username or url.query
            or url.fragment or not base.endswith("/")
        ):
            raise ValueError(f"invalid fileset base URL for {source['id']}")
        return base
    match = re.fullmatch(r"https://github\.com/([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)", source["canonical_url"])
    if match is None:
        raise ValueError(f"expected a GitHub repository URL for {source['id']}")
    return f"https://raw.githubusercontent.com/{match[1]}/{source['commit']}/"


def download_files(base, output, hashes):
    with ThreadPoolExecutor(max_workers=8) as pool:
        downloads = []
        for name, digest in hashes.items():
            target = output / name
            target.parent.mkdir(parents=True, exist_ok=True)
            downloads.append(pool.submit(download, base + quote(name), target, digest))
        for result in downloads:
            result.result()


def extract(source, artifact, output):
    prefix = source["archive_prefix"] + "/"
    pending = inventory(source)
    root_files = set(source.get("archive_root_files", []))
    component = prefix.split("/", 1)[0]
    members = {prefix + name: name for name in pending.keys() - root_files}
    members.update({f"{component}/{name}": name for name in root_files})
    with tarfile.open(artifact, "r|*") as archive:
        for member in archive:
            name = members.get(member.name)
            if name not in pending:
                continue
            if not member.isfile():
                raise ValueError(f"unexpected archive entry type for {name}")
            target = output / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(member) as content, target.open("xb") as file:
                shutil.copyfileobj(content, file)
            check_file(target, pending.pop(name))
    if pending:
        raise ValueError(f"archive missing pinned members: {', '.join(sorted(pending))}")


def write_errata(status, feed, output):
    wanted = {str(entry["id"]) for entry in status["entries"]}
    upstream = {record["errata_id"]: record for record in feed if record["errata_id"] in wanted}
    sections = {f"RFC{number}": [] for number in status["checked_rfcs"]}
    for entry in status["entries"]:
        record = upstream.get(str(entry["id"]))
        if record is None or record["doc-id"] != entry["rfc"]:
            raise ValueError(f"missing or mismatched RFC Editor erratum {entry['id']}")
        report = [
            f"Erratum {entry['id']} | {entry['status']} | {entry['type']}",
            f"Section: {entry['section'] or '(unspecified)'}",
            "",
        ]
        for heading, key in (
            ("Original text", "orig_text"), ("Corrected text", "correct_text"), ("Notes", "notes"),
        ):
            text = record[key].replace("\r\n", "\n").replace("\r", "\n")
            report.extend((heading, text or "(none supplied)", ""))
        sections[entry["rfc"]].append("\n".join(report))
    output.mkdir()
    for rfc, reports in sections.items():
        heading = f"{rfc} errata | registry snapshot {status['retrieved']}\n\n"
        body = "\n".join(reports) if reports else "No errata listed in this snapshot.\n"
        (output / (rfc.lower() + ".txt")).write_bytes((heading + body).encode("utf-8"))


def unpack_rustdoc(source, sources, output):
    published = sources[source["artifact"]]
    zip_path = ROOT / published["path"]
    check_file(zip_path, published["sha256"])
    files = inventory(source)
    assets = {
        name.removeprefix("static.files/"): digest
        for name, digest in files.items() if name.startswith("static.files/")
    }
    api_files = {name: digest for name, digest in files.items() if not name.startswith("static.files/")}
    with ZipFile(zip_path) as archive:
        if set(archive.namelist()) - {".lock"} != api_files.keys():
            raise ValueError("published rustdoc file list differs from the inventory")
        for name, digest in api_files.items():
            content = archive.read(name)
            if name.endswith(".html"):
                asset_root = relpath("static.files", start=str(PurePosixPath(name).parent)) + "/"
                content = content.replace(b"/-/rustdoc.static/", asset_root.encode())
            target = output / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            check_file(target, digest)
    download_files(source["assets_url"], output / "static.files", assets)


def init_submodules(sources):
    submodules = [source for source in sources.values() if source["kind"] == "submodule"]
    missing = []
    for source in submodules:
        path = ROOT / source["path"]
        check_submodule_pin(path, source)
        if not (path / ".git").is_file():
            missing.append(path.relative_to(PROJECT))
    if missing:
        subprocess.run([
            "git", "-C", PROJECT, "submodule", "update", "--init", "--recursive", "--checkout",
            "--jobs", "3", "--", *missing,
        ], check=True)
    for source in submodules:
        path = ROOT / source["path"]
        if source.get("full_history") and git("rev-parse", "--is-shallow-repository", cwd=path) == "true":
            subprocess.run([
                "git", "-C", path, "fetch", "--unshallow", "--tags", source["canonical_url"],
            ], check=True)
        check_source(source)


def hydrate_source(source, sources):
    key = source["id"]
    kind = source["kind"]
    try:
        check_source(source)
    except (OSError, ValueError):
        pass
    else:
        print(f"Already present: {key}", flush=True)
        return

    path = ROOT / source["path"]
    ignore_path = str(path) + ("" if kind == "file" else "/")
    ignored = subprocess.run(["git", "-C", PROJECT, "check-ignore", "-q", "--", ignore_path])
    if ignored.returncode != 0 or git("ls-files", "--", str(path)):
        raise ValueError(f"refusing to write outside ignored untracked outputs: {path}")
    if path.exists() or path.is_symlink():
        raise ValueError(f"existing invalid output {path}. Remove that output before retrying.")
    print(f"Hydrating: {key}", flush=True)
    url = source.get("download_url", source["canonical_url"])
    with tempfile.TemporaryDirectory(prefix=".hydrate-", dir=ROOT) as temp:
        work = Path(temp)
        output = work / "output"
        if kind == "rustdoc":
            unpack_rustdoc(source, sources, output)
        elif kind == "errata":
            feed = work / "errata.json"
            # The live feed changes. The selected reading copies are pinned below.
            download(url, feed, None)
            status = read_json(ROOT / sources["rfc-editor-errata"]["path"])
            write_errata(status, read_json(feed), output)
            for name, digest in inventory(source).items():
                check_file(output / name, digest)
        elif kind == "file":
            download(url, output, source["sha256"])
        elif kind == "fileset":
            download_files(fileset_base_url(source), output, inventory(source))
        else:
            if "artifact" in source:
                artifact = ROOT / sources[source["artifact"]]["path"]
                check_file(artifact, source["sha256"])
            else:
                artifact = work / "download"
                download(url, artifact, source["sha256"])
            extract(source, artifact, output)
        path.parent.mkdir(parents=True, exist_ok=True)
        output.rename(path)
    check_source(source)


def hydrate(sources, required_only=False):
    for source in sources.values():
        if source["required"] and source["kind"] == "snapshot":
            check_source(source)
    init_submodules(sources)
    for source in sorted(sources.values(), key=lambda entry: not entry["required"]):
        if source["kind"] not in HYDRATED_KINDS or (required_only and not source["required"]):
            continue
        try:
            hydrate_source(source, sources)
        except HYDRATION_ERRORS as error:
            if source["required"]:
                raise
            print(f"Optional source {source['id']} could not hydrate: {error}", file=sys.stderr)
    return validate(sources)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate", help="check local sources without network calls")
    commands.add_parser("hydrate", help="initialize pinned submodules and fetch reference files").add_argument(
        "--required-only", action="store_true", help="skip optional downloads",
    )
    args = parser.parse_args()
    try:
        sources = load_manifest()
        if args.command == "validate":
            return validate(sources)
        return hydrate(sources, args.required_only)
    except HYDRATION_ERRORS as error:
        print(f"Corpus error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
