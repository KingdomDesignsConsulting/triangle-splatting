"""Read an atomic TS-T309 boundary without relaxing the historical path checks."""
import argparse
import json
from pathlib import Path
import sys
from unittest.mock import patch

import verify_bridge as review


EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
ATOMIC = ROOT / "Testing/TS-T307_resume-repeat-atomic"
sys.path.insert(0, str(ATOMIC))
from atomic_generation import verify_exact


def verify(campaign, pins, project=ROOT):
    campaign = review.physical(campaign, project)
    c = pins["continuous"]
    base = review.physical(campaign / c["output"], campaign)
    manifest_path = review.physical(campaign / "campaign.json", campaign)
    manifest_sha = review.sha(manifest_path.read_bytes())
    manifest = review.read(manifest_path, campaign, manifest_sha)
    generation_receipt = review.read(base / "generation-seal.json", campaign)
    seal = verify_exact(base / "generations", review.PRUNE, binding={
        "campaign_sha256":manifest_sha,"source_sha256":manifest["checkpoint_sha256"]},
        manifest_sha256=generation_receipt["manifest_sha256"])
    link = base / "resume_3000.pt"
    require = review.require
    require(link.is_symlink() and link.resolve(strict=True) == seal.payload
            and link.with_suffix(".json").is_symlink()
            and link.with_suffix(".json").resolve(strict=True) == seal.sidecar
            and seal.payload_sha256 == generation_receipt["payload_sha256"] == c["boundary_sha256"],
            "Compatibility links are not the exact sealed atomic generation")
    checkpoint = review.checkpoint

    def read_checkpoint(path, root, expected, step, resumable=True):
        if path == link:
            require(root == campaign and expected == seal.payload_sha256 and step == review.PRUNE and resumable,
                    "Unexpected use of the verified boundary")
            path = seal.payload
        return checkpoint(path, root, expected, step, resumable=resumable)

    with patch.object(review, "checkpoint", read_checkpoint):
        result = review.verify(campaign,pins,project)
    return result | {"atomic_generation_manifest_sha256":seal.manifest_sha256,
                     "campaign_manifest_sha256":manifest_sha}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign",type=Path)
    parser.add_argument("--pins-sha256",required=True)
    args=parser.parse_args()
    run=args.campaign.absolute()
    print(json.dumps(verify(run,review.read(run/"readback-pins.json",run,args.pins_sha256)),indent=2,allow_nan=False))
