#!/usr/bin/env python3
"""Inventory upstream release candidates, not proven add-on compatibility."""
import argparse
import collections
import json
from pathlib import Path
import urllib.request

def inventory(versions):
    pairs = collections.defaultdict(list)
    for version in versions:
        for mc in version.get("game_versions", []):
            for loader in version.get("loaders", []):
                if loader in {"fabric","forge","neoforge","quilt"}:
                    pairs[(mc,loader)].append(version)
    result = []
    for (mc,loader), candidates in sorted(pairs.items()):
        # Prefer latest stable release when available; identify beta-only branches.
        stable = [v for v in candidates if v["version_type"]=="release"]
        version = max(stable or candidates, key=lambda v:v["date_published"])
        files = version["files"]
        file = next((f for f in files if f.get("primary")),files[0])
        result.append({"minecraft":mc,"loader":loader,"upstream_version":version["version_number"],
                       "upstream_release_id":version["id"],"channel":version["version_type"],
                       "filename":file["filename"],"sha512":file["hashes"]["sha512"],
                       "candidate_count":len(candidates),"status":"candidate; license and runtime validation pending"})
    return {"upstream_records":len(versions),"candidate_pairs":len(result),
            "loader_counts":dict(collections.Counter(r["loader"] for r in result)),"matrix":result}

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    if args.input:
        versions=json.loads(args.input.read_text(encoding="utf-8-sig"))
    else:
        request=urllib.request.Request("https://api.modrinth.com/v2/project/rei/version",
                                     headers={"User-Agent":"REITranslationExpansion/0.1 (public compatibility audit)"})
        with urllib.request.urlopen(request,timeout=60) as response:
            versions=json.load(response)
    result=inventory(versions)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print({k:v for k,v in result.items() if k!="matrix"})
