"""Resolve the publicly released source scope from the adjacent core repository."""
from pathlib import Path
import json
import argparse
import hashlib

CORE = Path(__file__).resolve().parents[2] / "core"

def resolve(cases=(), mechanism=""):
    catalog = CORE / "catalog.json"
    data = json.loads(catalog.read_text("utf8"))
    sources = [{"id":key,"pack":item["pack"],"files":item["files"]}
               for key,item in data["examples"].items()
               if (not cases or any(str(case).lower() in key for case in cases))
               and mechanism.lower() in key]
    return {"schema_version":1,"scope":"v1.0.0","catalog_sha256":hashlib.sha256(catalog.read_bytes()).hexdigest(),
            "capabilities":sources,"source_adoption":"requires separate review"}

S12_WORKFLOWS = (
    "s12-cinematic-typography", "s12-title-card", "s12-pickem-transition",
    "s12-lower-third", "s12-motion-grammar", "s12-visual-integration",
)
RETIRED = ("s12-fabric-motion", "s12-procedural-cloth", "s12-fabric-banner")
S12_LOCK = "4da2b1b0054b8706f71df13d83221aeb7c77d6fc488587172be8c3f9c4b788f0"


def resolve_workflow(name):
    """Select an existing S12 workflow from the locked core, without importing a private catalog."""
    if name in RETIRED:
        raise ValueError("FABRIC_ROUTE_RETIRED")
    if name not in S12_WORKFLOWS:
        raise ValueError("Unsupported workflow")
    lock = (CORE / "s12/source-lock.json").read_bytes()
    if hashlib.sha256(lock).hexdigest() != S12_LOCK:
        raise ValueError("S12 source lock mismatch")
    sources = json.loads(lock)
    files = [f"s12/engine/{item}.mjs" for item in
             ("fabricMotion", "sceneController", "typographyMotion", "workflows")]
    files += [f"s12/research/{name}/SKILL.md", f"s12/research/{name}/references/workflow.md"]
    for file in files:
        path = CORE / file
        if path.resolve() != path or hashlib.sha256(path.read_bytes()).hexdigest() != sources[file]:
            raise ValueError(f"S12 source mismatch: {file}")
    return {"id": name, "entry": files[3], "export": "mountWorkflow", "skill": files[4],
            "guidance": files[5], "files": {file: sources[file] for file in files},
            "scope": "S12 non-fabric source only", "target_verification": "NOT_TESTED"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workflow")
    args = parser.parse_args()
    try:
        result = resolve_workflow(args.workflow) if args.workflow else resolve()
    except (ValueError, OSError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))
