"""Local Video job entrypoint. All workflows use the restored workbench only."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
suite = root.parent
central = suite / "core"
env = dict(os.environ, VISUAL_CORE_ROOT=str(central), VIDEO_WORKBENCH_ROOT=str(root),
           PYTHONNOUSERSITE="1", PYTHONUTF8="1",
           VISUAL_BROWSER_EXE=os.environ.get("VISUAL_BROWSER_EXE") or str(Path(os.environ["PROGRAMFILES(X86)"]) / "Microsoft/Edge/Application/msedge.exe"),
           FFPROBE=os.environ.get("FFPROBE") or "ffprobe")
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["create", "validate", "run", "openfilm-version"])
    args, rest = parser.parse_known_args()
    if args.action == "openfilm-version":
        command = ["scripts/run-openfilm.mjs", "--version"]
        raise SystemExit(subprocess.call(["node",*command],cwd=root,env=env))
    if args.action == "validate":
        if len(rest) != 1:
            parser.error("Supply one job directory")
        command = ["-c", "import sys,json;sys.path.insert(0,'scripts');from validate_production_job import validate;print(json.dumps(validate(sys.argv[1])))"]
    else:
        command = ["scripts/" + args.action + "_production_job.py"]
    raise SystemExit(subprocess.call([sys.executable,"-s","-B",*command,*rest],cwd=root,env=env))
