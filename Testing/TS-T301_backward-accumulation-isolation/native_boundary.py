"""Replay the same native Metal backward arguments at the extension boundary."""
import json
from pathlib import Path

import numpy as np
import torch


class NativeCapture:
    def __init__(self, original, output):
        self.original = original
        self.output = Path(output)

    def __getattr__(self, key):
        return getattr(self.original, key)

    def raster_backward_full_tilelist_simd(self, *args):
        fn = self.original.raster_backward_full_tilelist_simd
        keys = ("edge_normals", "edge_offsets", "phi_center", "sigma", "opacity",
                "colors", "depths", "normal_view", "background")
        original = fn(*args)
        torch.mps.synchronize()
        base = [tensor.detach().cpu().contiguous().numpy() for tensor in original]
        self.output.mkdir()
        records = []
        for _ in range(7):
            repeated = fn(*args)
            torch.mps.synchronize()
            row = {}
            for key, first, tensor in zip(keys, base, repeated):
                other = tensor.detach().cpu().contiguous().numpy()
                difference = np.abs(first - other)
                maximum = np.unravel_index(difference.argmax(), difference.shape)
                row[key] = dict(differing=int(np.count_nonzero(first.view(np.uint32) != other.view(np.uint32))),
                                finite=bool(np.isfinite(difference).all()), max_abs=float(difference[maximum]),
                                highest_index=[int(v) for v in maximum])
            records.append(row)
        with (self.output / "native-replay.json").open("x") as stream:
            json.dump(dict(native_function=fn.__name__, repeats=8, records=records), stream, indent=2, allow_nan=False)
            stream.write("\n")
        return original
