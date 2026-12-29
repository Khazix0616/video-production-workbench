"""Resolve the publicly released source scope from the adjacent core repository."""
from pathlib import Path
import json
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

if __name__ == "__main__":
    print(json.dumps(resolve(), ensure_ascii=False, indent=2))
