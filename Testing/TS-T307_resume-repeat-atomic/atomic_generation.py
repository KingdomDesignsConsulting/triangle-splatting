"""Atomic generations carrying the legacy resumable sidecar and payload."""
from contextlib import contextmanager
from dataclasses import dataclass
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile

HEX = re.compile(r"[0-9a-f]{64}")
PAYLOAD = re.compile(r"[A-Za-z0-9_-]+\.pt")
METADATA_LIMIT = 1 << 20


@dataclass(frozen=True)
class Seal:
    directory: Path
    step: int
    payload: Path
    sidecar: Path
    manifest_sha256: str
    payload_sha256: str


class PublicationUncertain(RuntimeError):
    """Rename succeeded, but parent directory durability was not confirmed."""

    def __init__(self, seal):
        self.seal = seal
        super().__init__("Generation may be visible. Verify its seal before retrying.")


def _store(root):
    root = Path(root).absolute()
    if root.resolve(strict=True) != root or not root.is_dir():
        raise ValueError("Store must be a physical directory")
    return root


def _identity(step, binding):
    if type(step) is not int or not 0 <= step < 1_000_000_000:
        raise ValueError("Invalid completed step")
    if (not isinstance(binding, dict) or not {"source_sha256", "campaign_sha256"} <= binding.keys()
            or any(not isinstance(k, str) or not k.endswith("_sha256")
                   or not isinstance(v, str) or not HEX.fullmatch(v) for k, v in binding.items())):
        raise ValueError("Invalid source and campaign binding")
    return dict(schema=1, completed_step=step, next_step=step + 1, binding=binding.copy())


def _names(step, payload_name):
    name = f"resume_{step:04d}.pt" if payload_name is None else payload_name
    if not isinstance(name, str) or not PAYLOAD.fullmatch(name):
        raise ValueError("Invalid legacy payload filename")
    return name, name.removesuffix(".pt") + ".json"


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode() + b"\n"


def _json(raw):
    def pairs(values):
        result = dict(values)
        if len(values) != len(result):
            raise ValueError("Duplicate metadata key")
        return result
    obj = json.loads(raw, object_pairs_hook=pairs)
    if not isinstance(obj, dict):
        raise ValueError("Expected a metadata object")
    return obj


@contextmanager
def _regular(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("Expected a regular generation file")
        yield stream


def _metadata(stream):
    raw = stream.read(METADATA_LIMIT + 1)
    if len(raw) > METADATA_LIMIT:
        raise ValueError("Oversized generation metadata")
    return raw


def _files(payload, sidecar, step, names):
    st = os.fstat(payload.fileno())
    payload_sha256 = hashlib.file_digest(payload, "sha256").hexdigest()
    payload.seek(0)
    raw = _metadata(sidecar)
    info = _json(raw)
    if (type(info.get("iteration")) is not int or info["iteration"] != step
            or info.get("resumable") is not True
            or type(info.get("bytes")) is not int or info["bytes"] != st.st_size
            or info.get("sha256") != payload_sha256
            or type(info.get("population")) is not int or info["population"] <= 0):
        raise ValueError("Legacy checkpoint sidecar does not match its payload or step")
    return {names[0]: dict(bytes=st.st_size, sha256=payload_sha256),
            names[1]: dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())}


def _sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


@contextmanager
def _lock(store):
    fd = os.open(store / ".publish.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("Invalid publication lock")
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def _generation(root, step):
    return root / f"step-{step:09d}"


def _seal(directory, step, names, manifest_sha256, files):
    return Seal(directory, step, directory / names[0], directory / names[1],
                manifest_sha256, files[names[0]]["sha256"])


@contextmanager
def _verified(directory, step, expected, names, manifest_sha256):
    if directory.resolve(strict=True) != directory or not directory.is_dir():
        raise ValueError("Generation directory is aliased")
    with _regular(directory / "manifest.json") as manifest:
        raw = _metadata(manifest)
    if hashlib.sha256(raw).hexdigest() != manifest_sha256:
        raise ValueError("Generation manifest digest differs from the pinned receipt")
    with _regular(directory / names[0]) as payload, _regular(directory / names[1]) as sidecar:
        files = _files(payload, sidecar, step, names)
        if raw != _canonical(dict(expected, files=files)):
            raise ValueError("Generation content, source, or campaign differs from the manifest")
        yield _seal(directory, step, names, manifest_sha256, files), payload


def open_exact(root, step, *, binding, manifest_sha256, payload_name=None):
    """Open the pinned generation and yield its seal and verified payload descriptor."""
    expected = _identity(step, binding)
    if not isinstance(manifest_sha256, str) or not HEX.fullmatch(manifest_sha256):
        raise ValueError("Require a pinned generation manifest digest")
    return _verified(_generation(_store(root), step), step, expected,
                     _names(step, payload_name), manifest_sha256)


def verify_exact(root, step, *, binding, manifest_sha256, payload_name=None):
    """Verify the requested generation. Never choose an earlier generation."""
    with open_exact(root, step, binding=binding, manifest_sha256=manifest_sha256,
                    payload_name=payload_name) as (seal, _):
        return seal


def publish(root, step, *, binding, writer, payload_name=None, before_rename=None):
    """Capture to the same filesystem and publish without replacing another generation."""
    root = _store(root)
    expected = _identity(step, binding)
    names = _names(step, payload_name)
    target = _generation(root, step)
    if os.path.lexists(target):
        raise FileExistsError(target)
    stage = Path(tempfile.mkdtemp(prefix=".incomplete-", dir=root))
    try:
        writer(stage / names[0])
        with _regular(stage / names[0]) as payload, _regular(stage / names[1]) as sidecar:
            files = _files(payload, sidecar, step, names)
            os.fsync(payload.fileno())
            os.fsync(sidecar.fileno())
        raw = _canonical(dict(expected, files=files))
        manifest_sha256 = hashlib.sha256(raw).hexdigest()
        with (stage / "manifest.json").open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        _sync_directory(stage)
        if before_rename is not None:
            before_rename(stage)
            with _verified(stage, step, expected, names, manifest_sha256):
                pass
        seal = _seal(target, step, names, manifest_sha256, files)
        with _lock(root):
            if os.path.lexists(target):
                raise FileExistsError(target)
            os.rename(stage, target)
            try:
                _sync_directory(root)
            except OSError as exc:
                raise PublicationUncertain(seal) from exc
        return seal
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def latest_verified(root, *, binding, trusted, payload_name=None):
    """Fall back across explicitly trusted receipts, in descending step order."""
    root = _store(root)
    _identity(0, binding)
    if (not isinstance(trusted, dict) or not trusted
            or any(type(k) is not int or not 0 <= k < 1_000_000_000
                   or not isinstance(v, str) or not HEX.fullmatch(v) for k, v in trusted.items())):
        raise ValueError("Require independently trusted step-to-manifest digests")
    rejected = []
    for step in sorted(trusted, reverse=True):
        try:
            return verify_exact(root, step, binding=binding, manifest_sha256=trusted[step],
                                payload_name=payload_name), rejected
        except (OSError, ValueError) as exc:
            rejected.append((step, str(exc)))
    raise ValueError(f"No trusted generation is usable: {rejected}")
