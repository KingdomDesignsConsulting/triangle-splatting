#!/usr/bin/env python3
"""Verify preserved research hashes using project files or verified ZIP members."""

import argparse
from collections import Counter
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
from zipfile import ZipFile


HASH = re.compile(r"[0-9a-fA-F]{64}")


def sha256(stream):
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    return digest.hexdigest()


def relative(name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != name or name == ".":
        raise ValueError(f"Invalid project-relative path: {name!r}")
    return path


class Resolver:
    def __init__(self, project, archive_dir, stack, prefer_archive=False):
        self.project = project.resolve()
        self.archive_dir = archive_dir
        self.stack = stack
        self.prefer_archive = prefer_archive
        self.catalog = json.loads((project / "Archive/ARCHIVE_CATALOG.json").read_text())
        locations = project / "docs/root_file_locations.json"
        self.relocated = json.loads(locations.read_text())["paths"] if locations.is_file() else {}
        testing_map = project / "docs/TESTING_VERSION_MAP.json"
        self.testing_paths = {}
        if testing_map.is_file():
            entries = json.loads(testing_map.read_text())["entries"]
            for entry in entries:
                source = relative(entry["original_path"])
                destination = relative(entry["new_path"])
                if source.parts[0] != "Testing" or destination.parts[0] != "Testing":
                    raise ValueError("Testing relocation must remain under Testing")
                self.testing_paths[source] = destination
        self.archives = {}
        self.hashes = {}

    def archive_member(self, path):
        for record in self.catalog:
            source = relative(record["source"])
            if source not in path.parents:
                continue
            name = relative(record["archive"])
            if len(name.parts) != 1:
                raise ValueError(f"Invalid archive filename: {name}")
            if name not in self.archives:
                raw = self.stack.enter_context((self.archive_dir / name).open("rb"))
                raw.seek(0, 2)
                size = raw.tell()
                raw.seek(0)
                if size != record["bytes"] or sha256(raw) != record["sha256"]:
                    raise ValueError(f"Archive integrity failed: {name}")
                archive = self.stack.enter_context(ZipFile(raw))
                manifest = json.loads(archive.read("ARCHIVE_MANIFEST.json"))
                if manifest["source"] != record["source"]:
                    raise ValueError(f"Archive source differs from catalog: {name}")
                members = manifest["entries"]
                valid = {entry["path"] for entry in members if entry["type"] == "file"}
                names = archive.namelist()
                if len(names) != len(set(names)) or len(members) != len({e["path"] for e in members}):
                    raise ValueError(f"Duplicate archive member: {name}")
                self.archives[name] = archive, valid
            archive, valid = self.archives[name]
            if path.as_posix() in valid:
                return archive.open(path.as_posix())
        return None

    def testing_path(self, path):
        if path.parts[0] == "pruning_diagnostics":
            path = PurePosixPath("Testing/ResearchRuns", *path.parts[1:])
        for ancestor in (path, *path.parents):
            if ancestor in self.testing_paths:
                return self.testing_paths[ancestor] / path.relative_to(ancestor)
        return None

    def digest(self, name):
        if name in self.hashes:
            return self.hashes[name]
        path = relative(name)
        live = self.project / path
        relocated = self.testing_path(path)
        if relocated is not None and (self.project / relocated).is_file():
            live = self.project / relocated
        if not live.is_file() and name in self.relocated:
            live = self.project / relative(self.relocated[name])
        member = self.archive_member(path) if self.prefer_archive else None
        if member is None and live.is_file():
            if not live.resolve().is_relative_to(self.project):
                raise ValueError(f"Live file resolves outside the project: {name}")
            with live.open("rb") as stream:
                result = sha256(stream), "live"
        else:
            if member is None:
                member = self.archive_member(path)
            if member is None:
                raise FileNotFoundError(name)
            with member as stream:
                result = sha256(stream), "archive"
        self.hashes[name] = result
        return result


def hash_maps(document):
    if isinstance(document, dict):
        if document and all(isinstance(v, str) and HASH.fullmatch(v) for v in document.values()):
            yield document
        else:
            for name, value in document.items():
                if name in {"sha256", "sha256_of_files", "dependencies_verified"} or name.endswith("_sha256"):
                    yield from hash_maps(value)


def read_manifest(spec):
    path, separator, member = spec.partition("::")
    if separator:
        with ZipFile(path) as archive:
            document = json.loads(archive.read(relative(member).as_posix()))
        if member == "ARCHIVE_MANIFEST.json":
            return {"sha256": {
                entry["path"]: entry["sha256"]
                for entry in document["entries"] if entry["type"] == "file"
            }}
        return document
    return json.loads(Path(path).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifests", nargs="+", help="JSON path or ZIP::member")
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--archive-dir", type=Path)
    parser.add_argument("--prefer-archive", action="store_true", help="exercise the archive even if a live file exists")
    args = parser.parse_args()
    archive_dir = args.archive_dir or args.project.resolve() / "Archive" / "verified-zips"
    failures = 0
    with ExitStack() as stack:
        resolver = Resolver(args.project, archive_dir, stack, args.prefer_archive)
        for manifest in args.manifests:
            counts = Counter()
            for expected in hash_maps(read_manifest(manifest)):
                for path, wanted in expected.items():
                    try:
                        actual, location = resolver.digest(path)
                        if actual != wanted.lower():
                            raise ValueError(f"expected {wanted}, got {actual}")
                        counts[location] += 1
                    except (OSError, ValueError) as exc:
                        print(f"{manifest}: {path}: {exc}", file=sys.stderr)
                        counts["failed"] += 1
            if not counts:
                print(f"{manifest}: no file hash map found", file=sys.stderr)
                counts["failed"] += 1
            print(f"{manifest}: {counts['live']} live, {counts['archive']} archived, {counts['failed']} failed")
            failures += counts["failed"]
    return bool(failures)


if __name__ == "__main__":
    sys.exit(main())
