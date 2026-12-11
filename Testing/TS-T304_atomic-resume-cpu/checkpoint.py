"""Immutable generation storage for the synthetic CPU resume prototype."""
import hashlib
import io
import json
import os
from pathlib import Path
import pickle
import re
import shutil
import tempfile

import torch


def identity(step, binding):
    if type(step) is not int or not 0 <= step < 1_000_000_000:
        raise ValueError("Invalid completed step")
    if not isinstance(binding, dict) or not binding or json.loads(json.dumps(binding, allow_nan=False)) != binding:
        raise ValueError("Invalid JSON fixture binding")
    return dict(schema=1, completed_step=step, next_step=step + 1, binding=binding)


def sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_synced(path, content):
    with path.open("xb") as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())


def decode(path, step, binding):
    manifest, state = (path / name for name in ("manifest.json", "state.pt"))
    if path.is_symlink() or any(p.is_symlink() or not p.is_file() for p in (manifest, state)):
        raise ValueError("Missing or aliased generation")
    expected = identity(step, binding)
    payload = state.read_bytes()
    metadata = dict(expected, bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
    if json.loads(manifest.read_bytes()) != metadata:
        raise ValueError("Manifest or payload mismatch")
    data = torch.load(io.BytesIO(payload), map_location="cpu", weights_only=True)
    if not isinstance(data, dict) or data.keys() != {"identity", "state"} or data["identity"] != expected:
        raise ValueError("Payload identity mismatch")
    if not isinstance(data["state"], dict):
        raise ValueError("Invalid state")
    return data["state"]


def publish(root, step, binding, state, *, before_publish=None):
    root = Path(root).resolve(strict=True)
    expected = identity(step, binding)
    target = root / f"step-{step:09d}"
    if target.exists() or target.is_symlink():
        raise FileExistsError(target)
    with io.BytesIO() as f:
        torch.save(dict(identity=expected, state=state), f)
        payload = f.getvalue()
    manifest = dict(expected, bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
    stage = Path(tempfile.mkdtemp(prefix=".incomplete-", dir=root))
    try:
        write_synced(stage / "state.pt", payload)
        write_synced(stage / "manifest.json", json.dumps(manifest, sort_keys=True).encode())
        if before_publish:
            before_publish(stage)
        decode(stage, step, binding)
        sync_directory(stage)
        os.rename(stage, target)
        sync_directory(root)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return target


def load(root, step, binding):
    identity(step, binding)
    return decode(Path(root).resolve(strict=True) / f"step-{step:09d}", step, binding)


def latest(root, binding):
    rejected = []
    for path in sorted(Path(root).resolve(strict=True).iterdir(), reverse=True):
        if not re.fullmatch(r"step-[0-9]{9}", path.name):
            continue
        step = int(path.name[5:])
        try:
            return step, load(root, step, binding), rejected
        except (OSError, TypeError, ValueError, RuntimeError, EOFError, pickle.UnpicklingError) as exc:
            rejected.append((path.name, str(exc)))
    raise ValueError(f"No usable generation: {rejected}")
