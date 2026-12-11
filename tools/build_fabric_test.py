#!/usr/bin/env python3
"""Build a local, deterministic Fabric localization test JAR. Not a release gate."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile
from audit import audit, inspect_jar, load_strings, NS

ROOT=Path(__file__).resolve().parents[1]
def json_bytes(data):
    return (json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode("utf-8")

def build(upstream, output, manifest_path):
    target=json.loads(manifest_path.read_text(encoding="utf-8"))
    locales, meta, digest=inspect_jar(upstream,target["sha512"])
    if (meta.get("id"),meta.get("version"),meta.get("license")) != ("roughlyenoughitems",target["upstream_version"],"MIT"):
        raise ValueError("Unexpected upstream metadata")
    if target["loader"]!="fabric":
        raise ValueError("Only Fabric test packaging is implemented")
    minecraft=target["minecraft"]
    if not re.fullmatch(r"\d+(?:\.\d+)+",minecraft):
        raise ValueError("Explicit stable Minecraft version required")
    translations={p.stem:load_strings(p.read_text(encoding="utf-8")) for p in (ROOT/"translations"/minecraft).glob("*.json")}
    if not translations:
        raise ValueError("No supplemental translations")
    checks=audit(locales,list(translations),translations)
    if checks["issues"]:
        raise ValueError(str(checks["issues"]))
    for row in checks["locales"]:
        if row["locale"] in translations and row["missing_after"]:
            raise ValueError(f"Locale {row['locale']} is not complete")
    if "en_us" in translations:
        raise ValueError("Do not replace English reference")
    loader_range=meta.get("depends",{}).get("fabricloader")
    if not isinstance(loader_range,str):
        raise ValueError("Missing upstream loader constraint")
    mod={
        "schemaVersion":1,"id":"rei_translation_expansion","version":"1.0.0-dev.1",
        "name":"REI Translation Expansion (Development)",
        "description":"Independent, AI-assisted supplemental translations for the exact REI release. Development test only.",
        "environment":"client","license":"MIT",
        "contact":{"sources":"https://github.com/romaintv20-stee-land-More/REI-Translation-Expansion"},
        "depends":{"minecraft":"="+minecraft,"fabricloader":loader_range,
                   "roughlyenoughitems":"="+target["upstream_version"]},
    }
    files={"fabric.mod.json":json_bytes(mod),"LICENSE":(ROOT/"LICENSE").read_bytes(),
           "META-INF/rei-translation-expansion-provenance.json":json_bytes({
               "upstream_sha512":digest,"upstream_version":target["upstream_version"],
               "minecraft":minecraft,"loader":"fabric","development_only":True,
               "ai_assisted":True,"runtime_tested":False,
               "included_locales":{code:len(entries) for code,entries in translations.items()}
           })}
    for code,entries in translations.items():
        if not re.fullmatch(r"[a-z0-9_]+",code):
            raise ValueError("Invalid locale code")
        if set(entries)&set(locales.get(code,{})):
            raise ValueError("Official translation collision")
        files[NS+code+".json"]=json_bytes(entries)
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(output) as z:
        if z.testzip() is not None or set(z.namelist())!=set(files):
            raise ValueError("JAR integrity verification failed")
        for code,entries in translations.items():
            overlay=load_strings(z.read(NS+code+".json"))
            official=locales.get(code,{})
            if overlay!=entries or set(overlay)&set(official):
                raise ValueError("Packaged overlay differs or collides with upstream")
            if set(locales["en_us"])-set(official|overlay):
                raise ValueError("Incomplete packaged locale")
    print(json.dumps({"jar":str(output),"sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
                      "entries":len(files),"locales":{code:len(entries) for code,entries in translations.items()},
                      "static_validation":"PASS","runtime_validation":"NOT_TESTED"},indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("upstream",type=Path)
    p.add_argument("--target",type=Path,default=ROOT/"targets/26.3-fabric.json")
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    build(a.upstream,a.output,a.target)
