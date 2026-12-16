"""Rebuild the first-party file list after editing the Reshala skill."""
from pathlib import Path
import hashlib
import json

base = Path(__file__).resolve().parents[1] / "skills"
paths = {"reshala": ["SKILL.md","agents/openai.yaml","README.md","install.py",
                     "dependencies.json","demo/CASE.txt","demo/funnel.csv"],
         "reshala-root-cause-analysis": ["SKILL.md","agents/openai.yaml"]}
for source in json.loads((base/"reshala/dependencies.json").read_text()).values():
    for name in source["skills"]:
        paths["reshala"].append(f"references/{name}.md")
files = {name:{p:hashlib.sha256((base/name/p).read_bytes()).hexdigest() for p in items}
         for name,items in paths.items()}
(base / "reshala/core-lock.json").write_text(json.dumps(files, indent=2,sort_keys=True)+"\n")
