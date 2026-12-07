#!/usr/bin/env python3
"""Plan, apply, or verify the approved Testing folder migration."""

import argparse
from contextlib import contextmanager
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import signal
import stat
import subprocess

REGISTER = Path("docs/TESTING_VERSION_REGISTER.md")
MAPPING = Path("docs/TESTING_VERSION_MAP.json")
ROW = re.compile(r"^\| \x60(TS-T\d{3})\x60 \| ([^|]+) \| ([^|]+) \| ([^|]+) \| \x60(Testing/[^\x60]+)\x60 \| ([^|]+) \|$", re.M)


def atomic(path, content):
    temporary = path.with_name(path.name + ".pending")
    with temporary.open("x", encoding="utf-8") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def write_json(path, value):
    atomic(path, json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def read_json(path):
    return json.loads(path.read_text())


def beneath(path, parent):
    return path == parent or parent in path.parents


def relative(name):
    path = PurePosixPath(name)
    if path.is_absolute() or path.as_posix() != name or ".." in path.parts or path.parts[0] != "Testing":
        raise ValueError(f"Invalid test path: {name}")
    return Path(name)


def entries_from_register(root):
    entries = []
    for identifier, date, experiment, revision, original, evidence in ROW.findall((root / REGISTER).read_text()):
        evidence = evidence.strip()
        entries.append(dict(id=identifier, original_path=original, experiment=experiment.strip(), date=date.strip(),
                            date_confidence="approximate" if evidence.startswith("Approx.") else "recorded",
                            original_revision=None if revision.strip() == "—" else revision.strip()))
    validate_entries(entries)
    return entries


def validate_entries(entries):
    if [row["id"] for row in entries] != [f"TS-T{i:03}" for i in range(1, 296)]:
        raise ValueError("The approved register must supply IDs TS-T001 through TS-T295")
    paths = {relative(row["original_path"]) for row in entries}
    if len(paths) != len(entries):
        raise ValueError("Duplicate original paths")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def assigned_paths(entries):
    return {relative(row["original_path"]): relative(row["new_path"]) for row in entries}


def moved_path(path, paths):
    for ancestor in (path, *path.parents):
        if ancestor in paths:
            return paths[ancestor] / path.relative_to(ancestor)
    return path


def canonical(root, path):
    try:
        return path.resolve(strict=True).relative_to(root)
    except (FileNotFoundError, RuntimeError, ValueError):
        return None


def git_roots(root):
    tracked = [Path(os.fsdecode(item)) for item in git(root, "ls-files", "-z").split(b"\0") if item]
    worktrees = [Path(os.fsdecode(line.removeprefix(b"worktree "))).resolve()
                 for line in git(root, "worktree", "list", "--porcelain", "-z").split(b"\0")
                 if line.startswith(b"worktree ")]
    return tracked, [q for q in worktrees if q != root]


def safe_walk(path):
    for here, directories, files in os.walk(path, followlinks=False):
        base = Path(here)
        if ".git" in directories:
            directories.remove(".git")
            yield base / ".git"
        for name in sorted(directories + files):
            yield base / name


def top_paths(paths):
    return [q for q in sorted(paths) if not any(a in paths for a in q.parents)]


def busy(root):
    # Check project arguments and open files belonging to other project processes.
    ps = subprocess.check_output(["/bin/ps", "-axo", "pid=,comm=,args="], text=True)
    processes = []
    for line in ps.splitlines():
        fields = line.strip().split(maxsplit=2)
        if len(fields) < 3:
            continue
        pid, executable, args = fields
        if int(pid) in {os.getpid(), os.getppid()} or Path(executable).name in {"zsh", "bash", "sh", "ps"}:
            continue
        if (str(root) + "/Testing/" in args or "Testing/run.py" in args
                or "migrate_testing_versions.py" in args):
            processes.append(pid)
    result = subprocess.run(["/usr/sbin/lsof", "-n", "-P", "-w", "-Fn", "+D", str(root / "Testing")],
                            capture_output=True, text=True)
    if result.returncode not in {0, 1} or result.stderr.strip():
        raise RuntimeError("Could not inspect open Testing files reliably")
    for line in result.stdout.splitlines():
        if line.startswith("p") and line[1:].isdigit() and int(line[1:]) not in {os.getpid(), os.getppid()}:
            processes.append(line[1:])
    return sorted(set(processes))


def alias_paths(root, paths):
    candidates = [root / "pruning_diagnostics"]
    testing = root / "Testing"
    for name in ("", "Shared", "ResearchRuns", "metal-tilelist-simd"):
        candidates.extend((testing / name).iterdir())
    for path in top_paths(paths):
        candidates.extend(safe_walk(root / path))

    aliases = {}
    for path in sorted(set(candidates)):
        if not path.is_symlink():
            continue
        source = path.relative_to(root)
        destination = canonical(root, path)
        if destination is None and not any(beneath(source, parent) for parent in paths):
            continue
        aliases[str(source)] = dict(target=os.readlink(path),
                                   resolved=None if destination is None else str(destination))
    return aliases


def build_plan(root, entries):
    tracked, worktrees = git_roots(root)
    active = busy(root)
    if active:
        raise RuntimeError(f"Testing is open in process IDs {', '.join(active)}")
    paths = {relative(row["original_path"]): row for row in entries}
    repos = {item.parent for base in top_paths(paths) for item in safe_walk(root / base)
             if item.name == ".git"}
    output = []
    actual = {}
    inodes = set()
    for old, row in sorted(paths.items(), key=lambda pair: (len(pair[0].parts), pair[0])):
        source = root / old
        if not source.is_dir() or source.is_symlink() or canonical(root, source) != old:
            raise ValueError(f"Expected physical directory at {old}")
        info = source.stat()
        key = (info.st_dev, info.st_ino)
        if key in inodes:
            raise ValueError(f"Duplicate physical directory at {old}")
        inodes.add(key)
        reasons = []
        if any(beneath(q, source) or beneath(source, q) for q in worktrees):
            reasons.append("registered Git worktree")
        if any(beneath(q, source) or beneath(source, q) for q in repos):
            reasons.append("contains or belongs to a nested Git repository")
        if any(beneath(q, old) for q in tracked):
            reasons.append("contains tracked paths in the active checkout")
        parent = moved_path(old.parent, actual)
        proposed = parent / f"{row['id']}_{old.name}"
        if not reasons and os.path.lexists(source.with_name(proposed.name)):
            reasons.append("destination already exists")
        destination = parent / old.name if reasons else proposed
        actual[old] = destination
        output.append(row | dict(new_path=str(destination), proposed_path=str(proposed),
                                 assignment_status="deferred" if reasons else "renamed",
                                 dependency_status="; ".join(reasons) if reasons else "legacy relative alias retained"))
    entries = sorted(output, key=lambda row: row["id"])
    if len({row["new_path"] for row in entries}) != len(entries):
        raise ValueError("Duplicate final destination")
    return dict(schema_version=1, next_id="TS-T296", entries=entries,
                legacy_links=alias_paths(root, actual), protected=protected_hashes(root))


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def protected_hashes(root):
    originals = [
        "output/9a168a98-9-approx-importance-v2/point_cloud/iteration_3000/point_cloud_state_dict.pt",
        "pruning_diagnostics/refinement_late_lr_sweep/late_lr_0.10/annealed_residual/best_psnr/point_cloud/iteration_3000/point_cloud_state_dict.pt",
        "Testing/ResearchRuns/dec04_train_main_v3/preprune_3000.pt",
        "Testing/ResearchRuns/dec04_train_main_v3/resume_3000.pt",
        "Testing/ResearchRuns/dec04_train_main_v3/resume_2500.pt",
    ]
    return {name: digest(root / name) for name in originals}


def inventory(root, entries, after=False):
    paths = assigned_paths(entries)
    legacy_aliases = {new.parent / old.name: new.name for old, new in paths.items() if old.name != new.name}
    result = {}
    for old in top_paths(paths):
        start = root / (paths[old] if after else old)
        for file in (start, *safe_walk(start)):
            name = file.relative_to(root)
            if after and file.is_symlink() and legacy_aliases.get(name) == os.readlink(file):
                continue
            name = name if after else moved_path(name, paths)
            mode = file.lstat().st_mode
            item = {"mode": mode}
            if stat.S_ISLNK(mode):
                item["target"] = os.readlink(file)
            elif stat.S_ISREG(mode):
                size = file.stat().st_size
                item.update(bytes=size, sha256=digest(file))
            elif not stat.S_ISDIR(mode):
                raise ValueError(f"Unexpected file type: {name}")
            key = str(name)
            if key in result:
                raise ValueError(f"Duplicate inventory entry: {key}")
            result[key] = item
    return result


def verify_aliases(root, plan):
    paths = assigned_paths(plan["entries"])
    for row in plan["entries"]:
        old = relative(row["original_path"])
        new = relative(row["new_path"])
        final = root / new
        if final.is_symlink() or not final.is_dir() or canonical(root, root / old) != new:
            raise ValueError(f"Experiment path mismatch: {old} -> {new}")
        if old.name != new.name:
            alias = root / new.parent / old.name
            if not alias.is_symlink() or os.readlink(alias) != new.name:
                raise ValueError(f"Expected safe relative alias: {alias}")
    for old, record in plan["legacy_links"].items():
        link = root / moved_path(Path(old), paths)
        if not link.is_symlink() or os.readlink(link) != record["target"]:
            raise ValueError(f"Existing symlink changed: {old}")
        resolved = record["resolved"]
        expected = moved_path(Path(resolved), paths) if resolved is not None else None
        if canonical(root, link) != expected:
            raise ValueError(f"Existing symlink changed resolution: {old}")


@contextmanager
def rename(root, audit, entries):
    done = []
    journal = audit / "rename-journal.jsonl"
    # Children are moved under their original parents. Their relative aliases
    # keep the same meaning when the parent is then moved.
    order = sorted((r for r in entries if r["assignment_status"] == "renamed"),
                   key=lambda r: (-len(relative(r["original_path"]).parts), r["id"]))
    with journal.open("x", buffering=1) as log:
        def note(event, source, dest):
            log.write(json.dumps(dict(event=event, source=str(source.relative_to(root)),
                                      destination=str(dest.relative_to(root)))) + "\n")
            os.fsync(log.fileno())

        def interrupt(_signum, _frame):
            raise InterruptedError("Migration interrupted")

        def rollback():
            for source, dest in reversed(done):
                if source.is_symlink():
                    recovery = audit / ("rolled-back-" + dest.name)
                    source.rename(recovery)
                if not source.exists() and dest.is_dir():
                    dest.rename(source)
                note("rolled_back", source, dest)

        handlers = {sig: signal.signal(sig, interrupt) for sig in (signal.SIGINT, signal.SIGTERM)}
        try:
            for row in order:
                source = root / relative(row["original_path"])
                dest = source.with_name(relative(row["new_path"]).name)
                if not source.is_dir() or source.is_symlink() or os.path.lexists(dest):
                    raise ValueError(f"Path changed after dry run: {source.relative_to(root)}")
                note("intent", source, dest)
                done.append((source, dest))
                source.rename(dest)
                source.symlink_to(dest.name, target_is_directory=True)
                note("complete", source, dest)
            yield
        except BaseException:
            for sig in handlers:
                signal.signal(sig, signal.SIG_IGN)
            rollback()
            raise
        finally:
            for sig, handler in handlers.items():
                signal.signal(sig, handler)


def update_register(root, entries):
    register = root / REGISTER
    text = register.read_text()
    text = text.replace("**Draft for architect verification · December 7, 2026**",
                        "**Architect-approved and assigned · December 7, 2026**")
    text = text.replace("It records the full current project-relative path for each folder.",
                        "It records each original and final project-relative path.")
    text = text.replace("**Proposed version** is a unique folder reference such as \x60TS-T001\x60. It is provisional. "
                        "The number follows the order of this register.",
                        "**Version** is a permanent experiment ID. Future discoveries and experiments take "
                        "the next unused ID, starting at \x60TS-T296\x60.")
    text = text.replace("| Proposed version | Date | Experiment | Current revision | Current folder | Date evidence |",
                        "| Version | Date | Experiment | Original revision | Original folder | Final folder | Status | Date evidence |")
    text = text.replace("|---|---|---|---|---|---|", "|---|---|---|---|---|---|---|---|")
    by_id = {row["id"]: row for row in entries}
    def render(match):
        identifier, date, experiment, revision, original, evidence = match.groups()
        row = by_id[identifier]
        status = "Renamed" if row["assignment_status"] == "renamed" else "Assigned · rename deferred"
        return f"| \x60{identifier}\x60 | {date} | {experiment} | {revision} | \x60{original}\x60 | \x60{row['new_path']}\x60 | {status} | {evidence} |"
    text, count = ROW.subn(render, text)
    if count != len(entries):
        raise ValueError("Register rows changed before finalization")
    text = text.replace("The link itself receives no proposed version.", "Compatibility links share the target's version.")
    text = text.split("## Approval and folder assignment")[0]
    text += "## Assignment and compatibility\n\n"
    text += "The [machine-readable map](TESTING_VERSION_MAP.json) records the final path, date confidence, and dependency decision for every ID. "
    text += "The legacy paths continue to resolve through relative aliases. Historical manifests retain their original bytes. "
    text += "This register documents the research workspace. Experiment output and many historical reports live in that local workspace.\n"
    for row in entries:
        if row["assignment_status"] == "deferred":
            text += f"\n\x60{row['id']}\x60 is assigned at \x60{row['original_path']}\x60. Physical rename deferred because it {row['dependency_status']}.\n"
    return text


def check(root, audit, plan):
    verify_aliases(root, plan)
    current = inventory(root, plan["entries"], after=True)
    expected = read_json(audit / "sha256-before.json")
    if current != expected:
        first = next(k for k in sorted(current.keys() | expected.keys()) if current.get(k) != expected.get(k))
        raise ValueError(f"Research data changed: {first}")
    if protected_hashes(root) != plan["protected"]:
        raise ValueError("Protected checkpoint changed")
    return dict(files=sum("sha256" in item for item in current.values()),
                bytes=sum(item.get("bytes", 0) for item in current.values()),
                preexisting_links=len(plan["legacy_links"]), approved=len(plan["entries"]),
                renamed=sum(row["assignment_status"] == "renamed" for row in plan["entries"]),
                deferred=[row["id"] for row in plan["entries"] if row["assignment_status"] == "deferred"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan", "apply", "verify"))
    parser.add_argument("--audit", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    audit = args.audit.resolve()
    if not audit.is_relative_to(root / "Archive"):
        raise ValueError("Use a private audit directory under Archive/")
    plan_file = audit / "dry-run-plan.json"
    if args.command == "plan":
        plan = build_plan(root, entries_from_register(root))
        audit.mkdir(parents=True, exist_ok=False)
        write_json(plan_file, plan)
        print(f"Dry run: {len(plan['entries'])} entries; "
              f"{sum(r['assignment_status']=='deferred' for r in plan['entries'])} deferred.", flush=True)
        return
    plan = read_json(plan_file)
    validate_entries(plan["entries"])
    if args.command == "verify":
        print(json.dumps(check(root, audit, plan)))
        return
    if any((audit / name).exists() for name in ("sha256-before.json", "rename-journal.jsonl")) or (root / MAPPING).exists():
        raise FileExistsError("Migration receipts already exist")
    if plan != build_plan(root, entries_from_register(root)):
        raise ValueError("Workspace changed after dry run")
    register = update_register(root, plan["entries"])
    mapping = {key: plan[key] for key in ("schema_version", "next_id", "entries")}
    # Prepare fully flushed documentation before touching any experiment folders.
    atomic(audit / "assigned-register.md", register)
    write_json(audit / "assigned-map.json", mapping)
    print("Hashing original experiment data", flush=True)
    write_json(audit / "sha256-before.json", inventory(root, plan["entries"]))
    if busy(root):
        raise RuntimeError("A test started during preflight")
    print("Applying folder prefixes and relative aliases", flush=True)
    with rename(root, audit, plan["entries"]):
        result = check(root, audit, plan)
        print(json.dumps(result), flush=True)
    write_json(audit / "verification.json", result)
    write_json(root / MAPPING, mapping)
    atomic(root / REGISTER, register)


if __name__ == "__main__":
    main()
