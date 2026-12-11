"""Finish the registered overnight queue after the prospective TS-T307 screen."""
from datetime import datetime, timezone
from decimal import Decimal
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
REPLAY = ROOT / "Testing/TS-T307_resume-repeat-atomic"
R307 = REPLAY / "campaign-repeat-20261211"
R309 = EXP / "campaign-4000-20261211"
WORK = ROOT / "Testing/worktrees/overnight-4k-to-6k-20261211"
BASE_BRANCH = "experiment/ts-t301-backward-isolation"
DIGEST = "ae647d9a0e8edd2e1551c04d48d7d6fc50178547a2884f7bd479417311b773c1"
code = sys.executable
REPLAY_STOP = "2026-12-11T12:16:00+00:00"
NETWORK_STOP = "2026-12-11T16:20:00+00:00"
def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def data(path):
    return json.loads(path.read_bytes())


def safe(path):
    return path.read_text().replace(str(ROOT), ".")


def emit(path,payload):
    with path.open("x",encoding="utf-8") as f:
        json.dump(payload,f,indent=2,allow_nan=False)
        f.write("\n")


def storage(path, payload):
    path.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n")


def active():
    with (REPLAY/"gpu-controller.lock").open("r") as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def driver(path, *args, env=None, stdout=None):
    return subprocess.run([code,"-B","Testing/run.py",str(path),*map(str,args)],
                          cwd=ROOT,env=env,stdout=stdout,check=True)


def allow_replay(score):
    if not score["passes_screen"]:
        return False
    hard_cap=Decimal("0.05")
    if Decimal(score["legacy_repeat_abs_camera_delta_range"]["max_db"]) > hard_cap:
        return False
    roles=("atomic-resumed_vs_legacy-a", "atomic-resumed_vs_legacy-b")
    return all(abs(Decimal(delta)) <= hard_cap for row in score["blocks"] for role in roles
               for delta in row["comparisons"][role]["camera_delta_db"].values())


def compact_307():
    seals=sorted(R307.glob("block-*/**/*-sealed.json"))
    return {"manifest_sha256":DIGEST,"sealed_gpu_arms":len(seals),
            "arm_receipts":{str(p.relative_to(R307)):sha(p) for p in seals},
            "deferrals":sum(data(p).get("status")=="DEFERRED" for directory in
                            (R307/"calm",R307/"preserved-initial-deferrals") for p in directory.glob("*-window-*.json"))}


def git(*args):
    return subprocess.check_output(["git",*args],cwd=WORK,text=True)


def finish(status):
    result = WORK / "Testing/TS-T310_6k-continuation-protocol/overnight-decision.json"
    storage(result,status)
    brief = WORK / "docs/multi-agent-engineering/22-2026-12-11_4K_TO_6K_OVERNIGHT_CLOSEOUT.md"
    base_text = [
        "# Triangle Splatting 4K-to-6K overnight closeout",
        "",
        "December 11, 2026 Pacific. Source and evidence stay on the experiment research branch.",
        "",
        "| Track | Outcome |",
        "|---|---|",
        f"| TS-T307 live resume | {status['TS-T307']['status']} · {status['TS-T307']['sealed_gpu_arms']} of 12 GPU arms sealed. |",
        "| TS-T308 CPU renderer reference | PASS · 20 synthetic fixture tests and independent reproduction. Clean Metal GPU qualification remains open. |",
        f"| TS-T309 nominal 4,000 | {status['TS-T309']['status']} |",
        f"| TS-T310 6,000-step recipe | Protocol recorded. GPU launch decision {status['TS-T310']['status']}. |",
        "",
        f"TS-T307 reason. {status['TS-T307'].get('reason','Bounded development and deterministic readback complete.')}",
        "",
        f"TS-T309 reason. {status['TS-T309']['reason']}",
        "",
        f"TS-T310 reason. {status['TS-T310']['reason']}",
        "",
        "The untouched final split remains sealed. Raw checkpoint and execution traces remain inside the physical checkout.",
        "",
        "[Structured decision and evidence](../../Testing/TS-T310_6k-continuation-protocol/overnight-decision.json)",
        "",
    ]
    brief.write_text("\n".join(base_text))
    mapping = WORK / "docs/TESTING_VERSION_MAP.json"
    entries=data(mapping)
    for row in entries["entries"]:
        id=row["id"]
        if id=="TS-T308":
            row.update(phase_status="PASS",dependency_status="20 synthetic CPU fixtures pass independently in the bounded standalone domain.")
        elif id in ("TS-T307","TS-T309","TS-T310"):
            track=status[id]
            row["phase_status"]="PASS" if track["status"]=="PASS" else "INCOMPLETE"
            row["dependency_status"]=track.get("reason",track["status"])
    storage(mapping,entries)
    register=WORK/"docs/TESTING_VERSION_REGISTER.md"
    lines=register.read_text().splitlines()
    for i,line in enumerate(lines):
        if line.startswith("| \x60TS-T308\x60"):
            lines[i]=line.replace("INCOMPLETE","PASS (20 CPU fixtures)")
        elif any(line.startswith(f"| \x60{id}\x60") and status[id]["status"]=="PASS" for id in ("TS-T307","TS-T309")):
            lines[i]=line.replace("INCOMPLETE","PASS (recorded bounded scope)")
    register.write_text("\n".join(lines)+"\n")
    scoped=[result,brief,mapping,register]
    for path, relative in (
        (R307/"verified-replay-result.json","Testing/TS-T307_resume-repeat-atomic/verified-replay-result-20261211.json"),
        (R309/"verified-bridge.json","Testing/TS-T309_4k-structural-resume-bridge/verified-bridge-20261211.json"),
        (R309/"bridge-quality-sealed.json","Testing/TS-T309_4k-structural-resume-bridge/bridge-quality-20261211.json"),
    ):
        if path.is_file() and path.stat().st_size:
            contents=json.loads(safe(path))
            target=WORK/relative
            storage(target,contents)
            scoped.append(target)
    git("add","-f","--",*[str(p.relative_to(WORK)) for p in scoped])
    git("diff","--cached","--check")
    git("commit","-m","Record overnight 4K-to-6K campaign decisions and verified evidence")
    print(git("rev-parse","HEAD").strip(),flush=True)
    git("push","origin",f"HEAD:refs/heads/{BASE_BRANCH}")


def main():
    if sha(R307/"campaign.json") != DIGEST:
        raise ValueError("Sealed TS-T307 manifest changed")
    status={"TS-T307":{},"TS-T309":{"status":"DEFERRED","reason":"Requires an independently passing TS-T307 screen."},
            "TS-T310":{"status":"HOLD","reason":"Requires 4K quality qualification and a live 4K horizon-transfer proof."}}
    try:
        deadline=datetime.fromisoformat(REPLAY_STOP)
        while not (R307/"evaluation-sealed.json").is_file() and datetime.now(timezone.utc) < deadline:
            if not active():
                break
            time.sleep(30)
        while active() and datetime.now(timezone.utc) < deadline:
            time.sleep(10)
        status["TS-T307"].update(compact_307())
        if not (R307/"evaluation-sealed.json").is_file():
            status["TS-T307"].update(status="DEFERRED",reason="The complete frozen evaluation matrix was unavailable by the replay gate.")
        else:
            verify=R307/"verified-replay-result.json"
            if not verify.exists():
                driver(REPLAY/"verify_replay.py",R307,"--manifest-sha256",DIGEST)
            score=data(verify)["psnr_screen"]
            ready=allow_replay(score)
            status["TS-T307"].update(status="PASS" if ready else "HOLD",
                reason="All bounded replay and cross-arm development gates passed." if ready else "A practical image drift gate held.",
                result_sha256=sha(verify),passing_blocks=score["passing_blocks"])
            if ready:
                print("TS-T307 PASS; starting nominal-4000 bridge",flush=True)
                driver(EXP/"bridge.py","run",R309,"--manifest-sha256",sha(R309/"campaign.json"),
                       "--deadline-utc",NETWORK_STOP,"--torch-cache",EXP/"weight-cache/torch")
                bridge=data(R309/"bridge-result.json")
                status["TS-T309"].update(status=bridge["status"],reason=bridge.get("reason","Both development comparisons were executed."),
                                        result_sha256=sha(R309/"bridge-result.json"))
                if bridge["status"]=="COMPLETED_4000":
                    scopes={}
                    for role,rec in bridge["evaluations"].items():
                        evaluation_dir=R309/rec["evaluation_dir"]
                        items={p.name:sha(p) for p in evaluation_dir.glob("*.json")}
                        scopes[role]=rec | {"receipts":items}
                    status["TS-T309"]["development_evaluations"]=scopes
                    quality_passes = {}
                    for role, rec in scopes.items():
                        evaluation = data(R309 / rec["evaluation_dir"] / "evaluation.json")
                        comparison = evaluation["comparison"]
                        md = comparison["mean_delta"]
                        rd = comparison["mean_relative_delta"]
                        v = evaluation["checkpoints"]
                        worst_detail = max(v["4000"]["per_camera"][cam]["detail_mae"] /
                                           v["3000"]["per_camera"][cam]["detail_mae"] - 1.0
                                           for cam in comparison["per_camera_delta"])
                        checks = {"detail":rd["detail_mae"] <= -0.05, "fine":rd["fine_relative_error"] <= -0.03,
                                  "majority":comparison["cameras_with_detail_improvement"] >= 8,
                                  "mean_psnr":md["psnr"] >= -0.05, "worst_psnr":comparison["worst_psnr_delta"] >= -0.25,
                                  "ssim":md["ssim"] >= -0.001, "lpips":md["lpips"] <= 0.002,
                                  "worst_detail":worst_detail <= 0.10}
                        quality_passes[role] = all(checks.values())
                        rec["quality_checks"] = checks
                        rec["mean_quality_delta"] = md
                        rec["relative_detail_delta"] = rd
                    if all(quality_passes.values()):
                        status["TS-T309"].update(status="PASS",reason="Both 4K lineages passed the prospective development-image gates.")
                        status["TS-T310"]["reason"]="4K development quality passed. 6K still requires the live 4K horizon-transfer proof and verified resource forecast."
                    else:
                        status["TS-T309"].update(status="HOLD",reason="Both 4K lineages ran, with at least one development-image gate missed.")
                        status["TS-T310"]["reason"]="The 4K development comparison did not meet every advancement gate."
    except (OSError,RuntimeError,ValueError,KeyError,subprocess.CalledProcessError) as exc:
        if not status["TS-T307"].get("status"):
            status["TS-T307"].update(compact_307())
            status["TS-T307"].update(status="INCOMPLETE",reason="Resume evidence could not be fully verified.")
        elif status["TS-T307"]["status"]=="PASS":
            status["TS-T309"].update(status="INCOMPLETE",reason="The registered bridge execution needs recovery or verification.")
        status["execution_note"]=str(exc).replace(str(ROOT),".")
        print(status["execution_note"],flush=True)
    finish(status)


if __name__=="__main__":
    main()
