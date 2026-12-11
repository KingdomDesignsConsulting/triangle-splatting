"""Synthetic six-group Adam checkpoint and crash recovery tests."""
import argparse
import copy
from pathlib import Path
import random

import torch

from checkpoint import latest, load, publish

GROUPS = ("f_dc", "f_rest", "opacity", "triangles_points", "sigma", "mask")
BINDING = {"fixture": "synthetic-six-group-v1", "backend": "cpu", "torch": str(torch.__version__)}


class Trainer:
    def __init__(self, parameters=None):
        if parameters is None:
            parameters = {name: torch.arange(12, dtype=torch.float64).reshape(4, 3) + i
                          for i, name in enumerate(GROUPS)}
        self.params = {name: torch.nn.Parameter(parameters[name].detach().clone()) for name in GROUPS}
        self.schedule = {"lr": .01, "decay": .9}
        groups = [{"name": name, "params": [self.params[name]]} for name in GROUPS]
        self.adam = torch.optim.Adam(groups, lr=self.schedule["lr"], eps=1e-15)
        self.refill = [0, 1, 2]
        self.queue = []
        self.py_rng = random.Random(12)
        self.torch_rng = torch.Generator(device="cpu").manual_seed(34)
        self.topology = list(range(len(self.params[GROUPS[0]])))
        self.step = 0

    def snapshot(self):
        return dict(parameters={name: p.detach().clone() for name, p in self.params.items()},
                    optimizer=copy.deepcopy(self.adam.state_dict()), schedule=self.schedule.copy(),
                    refill=self.refill.copy(), queue=self.queue.copy(), topology=self.topology.copy(),
                    py_rng=self.py_rng.getstate(), torch_rng=self.torch_rng.get_state())

    @classmethod
    def restore(cls, step, state):
        saved = state["optimizer"]
        groups = saved["param_groups"]
        if [group["name"] for group in groups] != list(GROUPS):
            raise ValueError("Optimizer group order changed")
        ids = [group["params"][0] for group in groups if len(group["params"]) == 1]
        if len(ids) != len(GROUPS) or len(set(ids)) != len(GROUPS) or set(ids) != saved["state"].keys():
            raise ValueError("Optimizer bindings do not match saved state")
        for name, idx in zip(GROUPS, ids):
            if any(saved["state"][idx][k].shape != state["parameters"][name].shape
                   for k in ("exp_avg", "exp_avg_sq")):
                raise ValueError("Optimizer moments do not match the parameter")
        t = cls(state["parameters"])
        t.adam.load_state_dict(copy.deepcopy(saved))
        assert all(g["params"][0] is t.params[g["name"]] for g in t.adam.param_groups)
        t.schedule, t.refill = state["schedule"].copy(), state["refill"].copy()
        t.queue, t.topology = state["queue"].copy(), state["topology"].copy()
        t.step = step
        t.py_rng.setstate(state["py_rng"])
        t.torch_rng.set_state(state["torch_rng"])
        return t

    def advance(self):
        self.step += 1
        if not self.queue:
            self.queue = self.refill.copy()
        camera = self.queue.pop(self.py_rng.randrange(len(self.queue)))
        noise = torch.rand((), generator=self.torch_rng)
        for group in self.adam.param_groups:
            group["lr"] = self.schedule["lr"] * self.schedule["decay"] ** self.step
        loss = sum((p - camera - noise).square().mean() for p in self.params.values())
        loss.backward()
        self.adam.step()
        self.adam.zero_grad(set_to_none=True)
        return camera, loss.item()

    def prune(self, keep):
        for group in self.adam.param_groups:
            old = group["params"][0]
            new = torch.nn.Parameter(old.detach()[keep].clone())
            moments = self.adam.state.pop(old)
            for key in ("exp_avg", "exp_avg_sq"):
                moments[key] = moments[key][keep].clone()
            self.adam.state[new] = moments
            self.params[group["name"]] = new
            group["params"][0] = new
        self.topology = [self.topology[i] for i in keep]


def equal(a, b):
    if isinstance(a, torch.Tensor):
        assert a.dtype == b.dtype and torch.equal(a, b)
    elif isinstance(a, dict):
        assert a.keys() == b.keys()
        for k in a:
            equal(a[k], b[k])
    else:
        assert a == b


def expect(error, call):
    try:
        call()
    except error:
        return
    raise AssertionError(f"Expected {error.__name__}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    out = cli.parse_args().output
    assert out.absolute() == out.resolve() and out.resolve().is_relative_to(Path(__file__).resolve().parent)
    out.mkdir(exist_ok=False)
    torch.set_num_threads(1)
    control = Trainer()
    control.advance()
    state_one = control.snapshot()
    first = publish(out, 1, BINDING, state_one)
    resumed = Trainer.restore(1, load(out, 1, BINDING))
    equal(resumed.snapshot(), state_one)
    assert resumed.advance() == control.advance()
    equal(resumed.snapshot(), control.snapshot())
    print("PASS exact round trip and normal Adam update")

    control.prune([0, 2, 3])
    state_two = control.snapshot()
    before = (first / "state.pt").read_bytes()
    expect(FileExistsError, lambda: publish(out, 1, BINDING, state_one))

    def interrupt(_):
        raise KeyboardInterrupt

    def corrupt(path):
        (path / "state.pt").write_bytes(b"truncated")

    expect(KeyboardInterrupt, lambda: publish(out, 2, BINDING, state_two, before_publish=interrupt))
    expect(ValueError, lambda: publish(out, 2, BINDING, state_two, before_publish=corrupt))
    orphan = out / ".incomplete-test"
    orphan.mkdir()
    corrupt(orphan)
    step, previous, rejected = latest(out, BINDING)
    assert (step, rejected) == (1, [])
    equal(previous, state_one)
    assert (first / "state.pt").read_bytes() == before
    print("PASS interrupted and corrupt staging preserve prior generation")

    second = publish(out, 2, BINDING, state_two)
    assert latest(out, BINDING)[0] == 2
    rebound = Trainer.restore(2, load(out, 2, BINDING))
    equal(rebound.snapshot(), state_two)
    for _ in range(2):
        assert rebound.advance() == control.advance()
        equal(rebound.snapshot(), control.snapshot())
    assert len(rebound.params[GROUPS[0]]) == 3
    broken = copy.deepcopy(state_two)
    broken["optimizer"]["param_groups"][0]["name"] = "wrong"
    expect(ValueError, lambda: Trainer.restore(2, broken))
    print("PASS structural rebinding, Adam continuation and camera refill")

    corrupt(second)
    step, previous, rejected = latest(out, BINDING)
    assert step == 1 and [name for name, _ in rejected] == [second.name]
    equal(previous, state_one)
    expect(ValueError, lambda: load(out, 1, dict(BINDING, backend="wrong")))
    print("PASS committed corruption fallback and fixture binding")


if __name__ == "__main__":
    main()
