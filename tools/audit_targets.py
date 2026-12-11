#!/usr/bin/env python3
"""Download unique pinned upstream candidate archives for local evidence only."""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import urllib.request
import zipfile

def digest(data):
    return hashlib.sha512(data).hexdigest()

def analyze(row, versions, cache):
    v=versions[row["upstream_release_id"]]
    file=next(f for f in v["files"] if f["hashes"]["sha512"]==row["sha512"])
    path=cache/(row["sha512"]+".jar")
    try:
        if not path.exists():
            request=urllib.request.Request(file["url"],headers={"User-Agent":"REITranslationExpansion/0.1 (public compatibility audit)"})
            with urllib.request.urlopen(request,timeout=60) as response:
                raw=response.read(128*1024*1024+1)
            if len(raw)>128*1024*1024 or digest(raw)!=row["sha512"]:
                raise ValueError("Artifact size or hash verification failed")
            tmp=path.with_suffix(".tmp")
            tmp.write_bytes(raw)
            tmp.replace(path)
        raw=path.read_bytes()
        if digest(raw)!=row["sha512"]:
            raise ValueError("Cached archive hash mismatch")
        with zipfile.ZipFile(path) as z:
            names=z.namelist()
            if len(names)!=len(set(names)):
                duplicate_entries=True
            else:
                duplicate_entries=False
            license_paths=[n for n in names if "/" not in n and n.lower().startswith(("license","copying"))]
            license_texts=[z.read(n).decode("utf-8","replace")[:32768] for n in license_paths]
            mit_notice=any("MIT License" in t and "Permission is hereby granted" in t for t in license_texts)
            fabric={}
            if "fabric.mod.json" in names:
                fabric=json.loads(z.read("fabric.mod.json"))
            metadata_paths=[n for n in ("fabric.mod.json","META-INF/mods.toml","META-INF/neoforge.mods.toml","mcmod.info") if n in names]
            forge_metadata="\n".join(z.read(n).decode("utf-8","replace")[:32768] for n in metadata_paths if n.endswith(".toml"))
            declared=fabric.get("license")
            if not declared and forge_metadata:
                import re
                match=re.search(r'(?m)^\s*license\s*=\s*["\']([^"\']+)',forge_metadata)
                declared=match.group(1) if match else None
            english=[n for n in names if "/lang/" in n and n.lower().endswith(("/en_us.json","/en_us.lang"))]
            lang_files=[n for n in names if "/lang/" in n and n.endswith((".json",".lang"))]
            count={}
            for n in english:
                if n.endswith(".json"):
                    obj=json.loads(z.read(n))
                    if isinstance(obj,dict):
                        count[n]=len(obj)
                else:
                    count[n]=sum("=" in line and not line.startswith("#") for line in z.read(n).decode("utf-8","replace").splitlines())
            license_status=("MIT declared with archive MIT notice" if declared=="MIT" and mit_notice
                            else "MIT notice present; metadata or scope requires review" if mit_notice
                            else "license requires review")
            return {"sha512":row["sha512"],"verified":True,"archive_bytes":len(raw),
                    "declared_license":declared,"mit_notice":mit_notice,"license_status":license_status,
                    "license_paths":license_paths,"metadata_paths":metadata_paths,
                    "fabric_mod_id":fabric.get("id"),"fabric_mod_version":fabric.get("version"),
                    "fabric_depends":fabric.get("depends"),"english_sources":count,
                    "language_file_count":len(lang_files),"duplicate_zip_entries":duplicate_entries}
    except Exception as exc:
        return {"sha512":row["sha512"],"verified":False,"error":str(exc)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory",type=Path,required=True)
    p.add_argument("--index",type=Path,required=True)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    inventory=json.loads(a.inventory.read_text(encoding="utf-8-sig"))
    versions={v["id"]:v for v in json.loads(a.index.read_text(encoding="utf-8-sig"))}
    unique={r["sha512"]:r for r in inventory["matrix"]}
    a.cache.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as executor:
        evidence=list(executor.map(lambda r:analyze(r,versions,a.cache),unique.values()))
    by_hash={r["sha512"]:r for r in evidence}
    rows=[dict(r,evidence=by_hash[r["sha512"]]) for r in inventory["matrix"]]
    summary={
        "candidate_pairs":len(rows),
        "unique_archives":len(evidence),
        "hash_verified_archives":sum(r["verified"] for r in evidence),
        "verified_candidate_pairs":sum(r["evidence"]["verified"] for r in rows),
        "license_evidence_counts":dict(collections.Counter(r.get("license_status","archive unavailable") for r in evidence)),
        "english_source_count_distribution":dict(collections.Counter(sum(r.get("english_sources",{}).values()) for r in evidence if r["verified"])),
        "runtime_validated_pairs":0
    }
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps({"summary":summary,"matrix":rows},indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))
    for r in evidence:
        if not r["verified"]:
            print("FAILED",r["sha512"][:12],r["error"])

if __name__=="__main__":
    main()
