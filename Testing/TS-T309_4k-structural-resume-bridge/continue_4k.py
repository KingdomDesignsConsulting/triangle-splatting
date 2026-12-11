"""Continue sealed TS-T309 arms with the corrected atomic readback."""
from datetime import datetime, timezone
import inspect
import json
from pathlib import Path
import shutil
import subprocess
import sys

import bridge
import overnight_queue as overnight
import verify_atomic_bridge


EXP, ROOT = bridge.EXP, bridge.ROOT
CAMPAIGN = EXP / "campaign-4000-20261211"
SIX = ROOT / "Testing/TS-T310_6k-continuation-protocol"
SECONDS_END = "2026-12-11T16:20:00+00:00"


def continue_four(expected):
    source = inspect.getsource(bridge.run)
    left = source.index('        pin_path=campaign/"readback-pins.json"')
    right = source.index('        job(campaign,deadline,"bridge-development"',left)
    source = source[:left] + """        pin_path = campaign / "readback-pins.json"
        require(read(pin_path) == pins, "Original readback pins changed")
        verified = verify_atomic_bridge.verify(campaign, pins)
        write(campaign / "verified-bridge-recovered.json", verified)
        require(verified["status"] == "PASS", "Independent atomic structural readback failed")
""" + source[right:]
    old = '        baseline=arm/"resume_3000.pt"'
    require = bridge.require
    require(source.count(old)==1,"Unexpected baseline source anchor")
    source = source.replace(old,'        baseline=(arm/"resume_3000.pt").resolve(strict=True)')
    namespace = dict(vars(bridge), verify_atomic_bridge=verify_atomic_bridge)
    exec(compile(source,"TS-T309 recovered independent bridge", "exec"),namespace)
    deadline = datetime.fromisoformat(SECONDS_END).timestamp()
    return namespace["run"](CAMPAIGN,expected,deadline,EXP/"weight-cache/torch")


def four_screen(result):
    data = bridge.read
    answer = {}
    for role, entry in result["evaluations"].items():
        report = CAMPAIGN / entry["evaluation_dir"] / "evaluation.json"
        parsed = data(report)
        comparison = parsed["comparison"]
        means = comparison["mean_delta"]
        relative = comparison["mean_relative_delta"]
        checkpoints = parsed["checkpoints"]
        worst = max(checkpoints["4000"]["per_camera"][cam]["detail_mae"] /
                    checkpoints["3000"]["per_camera"][cam]["detail_mae"] - 1
                    for cam in comparison["per_camera_delta"])
        checks = {"detail":relative["detail_mae"] <= -0.05, "fine":relative["fine_relative_error"] <= -0.03,
                  "majority":comparison["cameras_with_detail_improvement"] >= 8,
                  "mean_psnr":means["psnr"] >= -0.05, "worst_psnr":comparison["worst_psnr_delta"] >= -0.25,
                  "ssim":means["ssim"] >= -0.001, "lpips":means["lpips"] <= 0.002, "worst_detail":worst <= 0.10}
        trial = next(p for p in sorted(CAMPAIGN.glob(f"extend-{role}-attempt-*"),reverse=True)
                     if (p/"summary.json").is_file() and data(p/"summary.json")["status"]=="PASS")
        resource = data(trial/"summary.json")
        answer[role] = {"resource":{"wall_seconds":resource["wall_seconds"],"rss_peak_bytes":resource["rss_peak_bytes"],
                                  "steps":resource["steps"],"population":resource["population"]},
                        "checkpoint_4000_sha256":entry["checkpoint_4000_sha256"],"quality_checks":checks,
                        "mean_delta":means,"relative_delta":relative,"evaluation_sha256":bridge.sha(report)}
    return answer


def six_smoke(status):
    pins = bridge.sha(CAMPAIGN/"readback-pins.json")
    arms = status["TS-T309"]["development_evaluations"]
    deadline = datetime.fromisoformat(SECONDS_END).timestamp()
    rate = max(row["resource"]["wall_seconds"]/row["resource"]["steps"] for row in arms.values())
    free = shutil.disk_usage(SIX).free
    predicted = max(900,rate*1101*2 + 420)
    if max(row["resource"]["rss_peak_bytes"] for row in arms.values()) > 12 * 1024**3 or free < 12 * 1024**3 or \
            deadline-datetime.now(timezone.utc).timestamp() < predicted:
        return {"status":"HOLD","reason":"Measured time, free-space or memory headroom did not support the 6K smoke.",
                "forecast_seconds":predicted}
    prepared = SIX/"campaign-6001-smoke-20261211"
    go = SIX/"qualified-4k-go-20261211.json"
    bridge.write(go,{"status":"GO","experiment_id":"TS-T310","peer_pins_sha256":pins,
                     "scope":"TS-T309 4K quality and resource gate"})
    script=SIX/"extended_horizon.py"
    overnight.driver(script,"freeze",prepared,"--peer-campaign",CAMPAIGN,"--peer-pins-sha256",pins,"--role","continuous",
                     "--quality-go",go,"--quality-go-sha256",bridge.sha(go))
    for name in ("logs","calm"):
        (prepared/name).mkdir(exist_ok=True)
    expected = bridge.sha(prepared/"campaign.json")
    for role,budget in (("producer",490),("restored",130)):
        bridge.job(prepared,deadline,role,budget,lambda out,calm,_:
            ([script,"smoke",prepared,"--manifest-sha256",expected,"--role",role,"--stability",calm,"--output",out],out))
    return {"status":"PASS","reason":"Nominal-6001 smoke sealed and cold-restored the step-4000 generation through step 4081. Full 6000 training remains open.",
            "manifest_sha256":expected,"forecast_seconds":predicted,
            "producer_sha256":bridge.sha(prepared/"producer-sealed.json"),
            "restored_sha256":bridge.sha(prepared/"restored-sealed.json")}


def main():
    bridge.gpu.dependencies()
    for key in ("TMPDIR","TMP","TEMP","MPLCONFIGDIR","XDG_CACHE_HOME","PYTHONPYCACHEPREFIX"):
        import os
        os.environ[key]=str(CAMPAIGN/"cache")
    checked=overnight.compact_307() | {"status":"PASS","passing_blocks":3,
                "result_sha256":bridge.sha(overnight.R307/"verified-replay-result.json")}
    status={"TS-T307":checked,
            "TS-T309":{"status":"INCOMPLETE","reason":"Recovery is verifying the sealed live bridge."},
            "TS-T310":{"status":"HOLD","reason":"The 4K quality and resource gate has not passed."}}
    try:
        result=continue_four(bridge.sha(CAMPAIGN/"campaign.json"))
        bridge.write(CAMPAIGN/"bridge-result.json",result)
        if result["status"]=="COMPLETED_4000":
            outcomes = four_screen(result)
            passed = all(all(row["quality_checks"].values()) for row in outcomes.values())
            status["TS-T309"].update(status="PASS" if passed else "HOLD",
                reason="Both lineages reached step 4000. " + ("Both passed the frozen development quality gates."
                       if passed else "At least one frozen development quality gate was missed."),
                development_evaluations=outcomes,result_sha256=bridge.sha(CAMPAIGN/"bridge-result.json"))
            if passed:
                status["TS-T310"]=six_smoke(status)
        else:
            status["TS-T309"].update(status=result["status"],reason=result["reason"])
    except (OSError,RuntimeError,KeyError,ValueError,subprocess.CalledProcessError) as error:
        status["execution_note"]=str(error).replace(str(ROOT),".")
        if status["TS-T309"]["status"]=="PASS":
            status["TS-T310"].update(status="INCOMPLETE",reason="6K smoke was deferred or needs readback.")
        print(status["execution_note"],flush=True)
    recovered = CAMPAIGN/"verified-bridge-recovered.json"
    if recovered.is_file():
        relative="Testing/TS-T309_4k-structural-resume-bridge/verified-bridge-recovered-20261211.json"
        (overnight.WORK/relative).write_text(recovered.read_text())
        overnight.git("add","-f","--",relative)
    overnight.finish(status)


if __name__=="__main__":
    main()
