#!/usr/bin/env python3
"""Hydrate pinned references or check their availability without a network."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import quote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parent
HYDRATED_KINDS = {"archive", "file", "fileset", "generated"}
KINDS = HYDRATED_KINDS | {"submodule", "snapshot", "external"}
CATEGORIES = {"standard", "upstream behavior", "tooling", "informative"}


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
        if type(source["required"]) is not bool or source["offline_after_hydration"] is not (kind != "external"):
            raise ValueError(f"inconsistent availability for {key}")
        if source["required"] and kind == "external":
            raise ValueError(f"required source has no local material: {key}")
        if kind != "external":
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
        if kind in {"archive", "fileset"} and not hashes:
            raise ValueError(f"missing file inventory for {key}")
        if kind == "fileset":
            fileset_base_url(source)
        for name in source.get("required_entries", []):
            relative_path(name)
        sources[key] = source
    for source in sources.values():
        for key in source.get("inputs", []):
            if key not in sources or (source["required"] and not sources[key]["required"]):
                raise ValueError(f"unknown or optional input {key} for {source['id']}")
    return sources


def git(*args, cwd=PROJECT):
    return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()


def check_submodule(path, source):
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
    if kind == "generated":
        stamp = read_json(path / ".generation.json")
        if stamp["recipe"] != source["generation"] or not stamp["files"]:
            raise ValueError(f"generation inputs differ for {source['id']}")
        for name, digest in stamp["files"].items():
            if not valid_hash(digest):
                raise ValueError(f"invalid generated checksum for {name}")
            check_file(path / relative_path(name), digest)
        ipv4 = (path / "ipnet/struct.Ipv4Net.html").read_text(encoding="utf-8")
        for method in source["generation"]["ipv4_methods"]:
            if f'id="method.{method}"' not in ipv4:
                raise ValueError(f"generated API missing Ipv4Net::{method}")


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
        "ipnet-git", "ipnet-crate", "ipnet-rustdoc",
    )):
        raise ValueError("ipnet source commit pins disagree")
    packed_paths = set(inventory(source))
    git_paths = set(git("ls-files", cwd=repo).splitlines())
    comparison = meta["package_comparison"]
    if sorted(packed_paths - git_paths) != comparison["package_only"] or sorted(git_paths - packed_paths) != comparison["repository_only"]:
        raise ValueError("packaged and repository file lists disagree with the release record")
    changes = [name for name in sorted(packed_paths & git_paths) if sha256(packaged / name) != sha256(repo / name)]
    if changes != comparison["different_at_same_path"] or sha256(packaged / "Cargo.toml.orig") != sha256(repo / "Cargo.toml"):
        raise ValueError("unexpected packaged file differences")


def validate(sources):
    required_failures = 0
    available = 0
    for key, source in sources.items():
        if source["kind"] == "external":
            print(f"OPTIONAL LINK {key}: {source['scope']}")
            continue
        try:
            check_source(source)
        except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as error:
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


def download_fileset(source, output):
    base = fileset_base_url(source)
    with ThreadPoolExecutor(max_workers=8) as pool:
        downloads = []
        for name, digest in inventory(source).items():
            target = output / name
            target.parent.mkdir(parents=True, exist_ok=True)
            downloads.append(pool.submit(download, base + quote(name), target, digest))
        for result in downloads:
            result.result()


def extract(source, artifact, output):
    prefix = source["archive_prefix"] + "/"
    pending = dict(inventory(source))
    with tarfile.open(artifact, "r|*") as archive:
        for member in archive:
            if not member.name.startswith(prefix):
                continue
            name = member.name[len(prefix):]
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


def generate(source, sources, rust_bin, output):
    gen = source["generation"]
    env = {"PATH": os.defpath, "LC_ALL": "C", "TZ": "UTC"}
    rust_bin = rust_bin.resolve()
    rustc = rust_bin / "rustc"
    rustdoc = rust_bin / "rustdoc"
    version = subprocess.check_output([rustc, "--version", "--verbose"], text=True, env=env)
    actual = dict(line.split(": ", 1) for line in version.splitlines()[1:] if ": " in line)
    if any(actual[name] != gen["rustc"][name] for name in ("release", "commit-hash", "host")):
        raise ValueError(f"unexpected Rust toolchain in {rust_bin}: {version.splitlines()[0]}")
    if subprocess.check_output([rustdoc, "--version"], text=True, env=env).strip() != gen["rustdoc_version"]:
        raise ValueError(f"unexpected rustdoc version in {rust_bin}")
    cwd = ROOT / sources[source["inputs"][0]]["path"]
    subprocess.run([rustdoc, *gen["arguments"], "--out-dir", output], cwd=cwd, env=env, check=True)
    (output / ".lock").unlink(missing_ok=True)
    files = {
        path.relative_to(output).as_posix(): sha256(path)
        for path in sorted(output.rglob("*")) if path.is_file()
    }
    stamp = {"recipe": gen, "files": files}
    (output / ".generation.json").write_text(json.dumps(stamp, indent=2) + "\n", encoding="utf-8")


def hydrate(sources, rust_bin):
    # Check committed inputs first. Hydration writes only ignored destinations.
    for source in sources.values():
        if source["required"] and source["kind"] in {"submodule", "snapshot"}:
            check_source(source)
    for key, source in sources.items():
        kind = source["kind"]
        if kind not in HYDRATED_KINDS:
            continue
        try:
            check_source(source)
            print(f"Already present: {key}", flush=True)
            continue
        except (OSError, ValueError):
            pass
        path = ROOT / source["path"]
        ignore_path = str(path) + ("" if kind == "file" else "/")
        ignored = subprocess.run(["git", "-C", str(PROJECT), "check-ignore", "-q", "--", ignore_path])
        if ignored.returncode != 0 or git("ls-files", "--", str(path)):
            raise ValueError(f"refusing to write outside ignored untracked outputs: {path}")
        if path.exists() or path.is_symlink():
            raise ValueError(f"existing invalid output {path}. Remove that output before retrying.")
        if kind == "generated" and rust_bin is None:
            raise ValueError("supply --rust-bin with the pinned Rust toolchain's bin directory")
        print(f"Hydrating: {key}", flush=True)
        with tempfile.TemporaryDirectory(prefix=".hydrate-", dir=ROOT) as temp:
            work = Path(temp)
            output = work / "output"
            if kind == "generated":
                generate(source, sources, rust_bin, output)
            elif kind == "file":
                download(source["download_url"], output, source["sha256"])
            elif kind == "fileset":
                download_fileset(source, output)
            else:
                if "artifact" in source:
                    artifact = ROOT / sources[source["artifact"]]["path"]
                    check_file(artifact, source["sha256"])
                else:
                    artifact = work / "download"
                    download(source["download_url"], artifact, source["sha256"])
                extract(source, artifact, output)
            path.parent.mkdir(parents=True, exist_ok=True)
            output.rename(path)
        check_source(source)
    return validate(sources)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate", help="check local sources without network calls")
    commands.add_parser("hydrate", help="fetch and generate ignored outputs from pinned inputs").add_argument(
        "--rust-bin", type=Path, help="directory containing the pinned rustc and rustdoc binaries",
    )
    args = parser.parse_args()
    try:
        sources = load_manifest()
        if args.command == "validate":
            return validate(sources)
        return hydrate(sources, args.rust_bin)
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError, tarfile.TarError) as error:
        print(f"Corpus error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
