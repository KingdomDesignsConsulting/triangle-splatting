"""CPU filesystem regression tests for the live atomic generation adapter."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch

import atomic_generation as store

BINDING = {"source_sha256": "a" * 64, "campaign_sha256": "b" * 64,
           "renderer_sha256": "c" * 64}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def legacy(path, step, data):
    path.write_bytes(data)
    path.with_suffix(".json").write_text(json.dumps(dict(iteration=step, sha256=digest(data),
        bytes=len(data), resumable=True, population=7)), encoding="utf-8")


def write(root, step, data, **options):
    return store.publish(root, step, binding=BINDING,
                         writer=lambda path: legacy(path, step, data), **options)


def verify(root, step, pinned, binding=BINDING, **options):
    return store.verify_exact(root, step, binding=binding, manifest_sha256=pinned, **options)


def expect(error, operation):
    try:
        operation()
    except error as exc:
        return exc
    raise AssertionError(f"Expected {error.__name__}")


def child(root, role):
    if role == "crash":
        write(root, 2, b"interrupted state", before_rename=lambda _: os._exit(17))
        raise AssertionError("Interruption did not stop publication")
    peer = "race-b" if role == "race-a" else "race-a"

    def meet(_stage):
        (root / role).touch(exist_ok=False)
        until = time.monotonic() + 10
        while not (root / peer).is_file():
            if time.monotonic() >= until:
                raise TimeoutError("Peer never arrived at the publication barrier")
            time.sleep(.02)

    try:
        receipt = write(root, 3, role.encode(), before_rename=meet)
    except FileExistsError:
        raise SystemExit(23)
    print(receipt.manifest_sha256, flush=True)


def run(root):
    first = write(root, 1, b"prior generation")
    assert first.payload.name == "resume_0001.pt"
    assert verify(root, 1, first.manifest_sha256) == first
    with store.open_exact(root, 1, binding=BINDING, manifest_sha256=first.manifest_sha256) as (seal, stream):
        assert seal == first and stream.read() == b"prior generation"
    expect(ValueError, lambda: verify(root, 1, first.manifest_sha256,
                                     binding=dict(BINDING, source_sha256="d" * 64)))
    expect(ValueError, lambda: verify(root, 1, "d" * 64))
    expect(ValueError, lambda: write(root, 2, b"invalid base", payload_name="../resume_0002.pt"))
    original = {path: digest(path.read_bytes()) for path in first.directory.iterdir()}
    print("PASS strict exact receipt and legacy filename binding")

    def command(role):
        return [sys.executable, "-B", str(Path(__file__).resolve()), str(root), "--child", role]

    crashed = subprocess.run(command("crash"), check=False, timeout=15)
    assert crashed.returncode == 17
    assert not (root / "step-000000002").exists()
    remnants = list(root.glob(".incomplete-*"))
    assert len(remnants) == 1
    orphan_sha = digest((remnants[0] / "manifest.json").read_bytes())
    expect(FileNotFoundError, lambda: verify(root, 2, orphan_sha))
    recovered, rejected = store.latest_verified(root, binding=BINDING,
                                                trusted={2: orphan_sha, 1: first.manifest_sha256})
    assert recovered == first and [step for step, _ in rejected] == [2]
    assert original == {path: digest(path.read_bytes()) for path in first.directory.iterdir()}
    print("PASS killed child leaves orphan staging and an intact earlier generation")

    processes = [subprocess.Popen(command(role), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                 for role in ("race-a", "race-b")]
    try:
        results = [proc.communicate(timeout=15) for proc in processes]
    finally:
        for proc in processes:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    codes = [proc.returncode for proc in processes]
    assert sorted(codes) == [0, 23], (codes, results)
    winner = codes.index(0)
    latest = verify(root, 3, results[winner][0].strip())
    assert latest.payload.read_bytes() == (b"race-a", b"race-b")[winner]
    assert list(root.glob(".incomplete-*")) == remnants
    expect(FileExistsError, lambda: write(root, 3, b"clobbered"))
    assert verify(root, 3, latest.manifest_sha256) == latest
    print("PASS competing publishers get one immutable generation and one refusal")

    def corrupt_stage(path):
        (path / "resume_0004.pt").write_bytes(b"wrong")
    expect(ValueError, lambda: write(root, 4, b"expected", before_rename=corrupt_stage))
    assert not (root / "step-000000004").exists() and list(root.glob(".incomplete-*")) == remnants

    original_sync = store._sync_directory

    def sync(path):
        if path == root:
            raise OSError("simulated parent fsync failure")
        original_sync(path)

    with patch.object(store, "_sync_directory", sync):
        uncertainty = expect(store.PublicationUncertain, lambda: write(root, 5, b"visible generation"))
    visible = uncertainty.seal
    assert verify(root, 5, visible.manifest_sha256) == visible
    expect(FileExistsError, lambda: write(root, 5, b"unsafe retry"))
    visible.sidecar.write_text("{}", encoding="utf-8")
    expect(ValueError, lambda: verify(root, 5, visible.manifest_sha256))
    selected, rejected = store.latest_verified(root, binding=BINDING,
        trusted={5: visible.manifest_sha256, 3: latest.manifest_sha256, 1: first.manifest_sha256})
    assert selected == latest and [step for step, _ in rejected] == [5]
    assert original == {path: digest(path.read_bytes()) for path in first.directory.iterdir()}
    print("PASS corrupt staged/visible generations, explicit fallback, and post-rename uncertainty")

    custom = write(root, 2000, b"live filename")
    assert custom.payload.name == "resume_2000.pt" and custom.sidecar.name == "resume_2000.json"
    modified = json.loads((custom.directory / "manifest.json").read_bytes())
    modified["next_step"] = 666
    raw = json.dumps(modified, sort_keys=True, separators=(",", ":")).encode() + b"\n"
    (custom.directory / "manifest.json").write_bytes(raw)
    expect(ValueError, lambda: verify(root, 2000, custom.manifest_sha256))
    expect(ValueError, lambda: verify(root, 2000, digest(raw)))
    print("PASS exact 2000 filename and stage-to-next-step binding")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--child", choices=("crash", "race-a", "race-b"))
    args = cli.parse_args()
    directory = args.output.absolute()
    if directory.resolve() != directory or not directory.is_relative_to(Path(__file__).resolve().parent):
        cli.error("Use a physical output directory inside the registered experiment")
    if args.child:
        child(directory, args.child)
    else:
        directory.mkdir(exist_ok=False)
        run(directory)
