"""Frozen TS-T305 window and deterministic refill evidence."""
import hashlib
import json
from pathlib import Path
import random

START = 1500
END = 1550
POPULATION = 180268
ADAM_AT_START = 1499
REFILL_SHA = "f5a0861d94b9d0531a6cee15ce58de470681c41a19d438763b40cc496be71bd1"
CHECKPOINT_SHA = "5ff6f69574559de278ae36b9de83b3f41220440175c0861e280835f757fcafd2"
WINDOW_FIELDS = ("iteration", "camera", "population", "structural_events",
                 "pending_count", "pending_sha256", "refilled", "loop_flags")


def camera_digest(names):
    return hashlib.sha256(json.dumps(names, separators=(",", ":")).encode()).hexdigest()


def training_refill(split):
    names = sorted(Path(r["name"]).stem for r in split["images"] if r["split"] == "train")
    if len(names) != 255 or len(set(names)) != 255:
        raise ValueError("Unexpected training camera census")
    random.Random(0).shuffle(names)
    if camera_digest(names) != REFILL_SHA:
        raise ValueError("Training refill order changed")
    return names


def replay(state, refill):
    if state["iteration"] != START or len(state["cameras"]) != 30:
        raise ValueError("Unexpected start checkpoint or pending camera count")
    if camera_digest(refill) != REFILL_SHA:
        raise ValueError("Refill identity mismatch")
    flags = {k: int(state["loop"][k]) for k in ("new_round", "removed_them", "has_densified")}
    if flags != {"new_round": 0, "removed_them": 0, "has_densified": 1}:
        raise ValueError("Unexpected resumed trainer flags")
    queue = list(state["cameras"])
    rng = random.Random()
    rng.setstate(state["rng"]["python"])
    steps = []
    for i in range(START + 1, END + 1):
        refilled = not queue
        if refilled:
            queue = list(refill)
        camera = queue.pop(rng.randint(0, len(queue) - 1))
        steps.append(dict(iteration=i, camera=camera, population=POPULATION, structural_events=[],
                          pending_count=len(queue), pending_sha256=camera_digest(queue), refilled=refilled,
                          loop_flags=flags.copy()))
    if [r["iteration"] for r in steps if r["refilled"]] != [1531]:
        raise ValueError("Unexpected camera refill boundary")
    return steps
