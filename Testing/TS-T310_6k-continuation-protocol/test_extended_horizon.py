"""Read-only CPU probes for the nominal-6001 launcher."""
from io import BytesIO
from pathlib import Path
import random
import unittest

import torch
import extended_horizon as draft


class SuccessorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.horizon = draft.load_pinned("ts310_horizon", draft.PEER / "horizon.py")
        cls.split = draft.read(draft.SPLIT, draft.SPLIT_SHA)
        old = draft.ROOT / "Testing/ResearchRuns/TS-T251_dec04_train_main_v3/resume_3000.pt"
        _, prior = cls.horizon.checkpoint(torch, old,
            "4aaddefebd1e23ef708835eb9b23e263e43f25418922ad18dee8ee577f3c0af3")
        binding = cls.horizon.rebound_binding(prior["binding"])
        cls.state = dict(prior, binding=binding, iteration=3061)
        order = sorted(Path(row["name"]).stem for row in cls.split["images"] if row["split"] == "train")
        random.Random(0).shuffle(order)
        queue, rng = prior["cameras"].copy(), random.Random()
        rng.setstate(prior["rng"]["python"])
        for _ in range(60):
            queue.pop(rng.randrange(len(queue)))
        assert not queue
        queue = order.copy()
        queue.pop(rng.randrange(len(queue)))
        cls.state.update(cameras=queue, rng=dict(prior["rng"], python=rng.getstate()),
                         loop=dict(prior["loop"], new_round=1, removed_them=0))

    def test_successor_compiles_using_pinned_stock_source(self):
        legacy = self.horizon.legacy_module()
        compiled = draft.successor(self.horizon, legacy)
        self.assertEqual(compiled.__globals__["DEFAULT_RECIPE"], draft.recipe(self.horizon))
        self.assertEqual(compiled.__globals__["NOMINAL"], 6001)
        self.assertEqual(legacy.DEFAULT_RECIPE, self.horizon.BASE_RECIPE)
        self.assertNotIn(6001, self.horizon.HORIZONS)
        self.assertIn("if iteration < opt.iterations:", self.horizon.checked_stock(legacy))

    def test_projection_has_only_two_nominal_fields(self):
        old = self.state["binding"]
        new = draft.projected_binding(self.horizon, old)
        self.assertEqual(new["resolved_options"]["iterations"], 6001)
        self.assertEqual(new["recipe"], draft.recipe(self.horizon))
        new["resolved_options"]["iterations"] = 4000
        new["recipe"] = draft.recipe(self.horizon, 4000)
        self.assertEqual(new, old)

    def test_projection_refuses_changed_stock_objective(self):
        old = self.state["binding"]
        altered = dict(old, resolved_options=dict(old["resolved_options"], lambda_normals=0.0))
        with self.assertRaises(ValueError):
            draft.projected_binding(self.horizon, altered)

    def test_schedule_crosses_refills_and_normal_activation(self):
        rows = draft.sampler_plan(self.state, self.split)
        self.assertEqual(len(rows), 2939)
        for i, counter, pending in ((4000, 3996, 80), (5000, 4995, 100), (6000, 5994, 120)):
            self.assertTrue(rows[i]["prune"])
            self.assertEqual(rows[i]["adam_counter"], counter)
            self.assertEqual(rows[i-1]["adam_counter"], counter)
            self.assertEqual(rows[i]["pending"], pending)
        self.assertEqual(rows[5000]["normal_weight"], 0.0)
        self.assertEqual(rows[5001]["normal_weight"], 0.0001)
        self.assertTrue(rows[4081]["refill"])
        self.assertEqual(rows[4081]["pending"], 254)

    def test_schedule_refuses_terminal_4000_fixture(self):
        with self.assertRaises(ValueError):
            draft.sampler_plan(dict(self.state, iteration=4000), self.split)

    def test_projected_checkpoint_roundtrip(self):
        state = self.state
        projected = dict(state, binding=draft.projected_binding(self.horizon, state["binding"]))
        stream = BytesIO()
        torch.save(projected, stream)
        stream.seek(0)
        readback = torch.load(stream, map_location="cpu", weights_only=True)
        self.assertTrue(self.horizon.exact(torch, projected, readback))
        self.assertTrue(self.horizon.exact(torch, state, dict(readback, binding=state["binding"])))
