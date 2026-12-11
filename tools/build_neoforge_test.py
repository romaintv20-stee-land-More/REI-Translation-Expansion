#!/usr/bin/env python3
"""Build a deterministic NeoForge 26.3 development-only localization archive."""
import argparse
import hashlib
import json
from pathlib import Path
import tomllib
import zipfile
from audit import NS, load_strings, audit
from build_fabric_test import ROOT, json_bytes

SHA="5693ec23590ce87910b0f05e0215a2597131fe8e5bb8632fb3992708ae61f1d6709db6f6c3f533d791c50fabc2a60207792b8cc8b6da52e3df1a546ddf574683"
MOD="rei_translation_expansion"
META='''license = "MIT"
[[mods]]
modId = "rei_translation_expansion"
version = "1.0.0-dev.1"
displayName = "REI Translation Expansion (Development)"
authors = "romain_tv20"
description = "Independent AI-assisted supplemental translations. Development test only."
[[dependencies.rei_translation_expansion]]
modId = "minecraft"
type = "required"
versionRange = "[26.3]"
ordering = "NONE"
side = "BOTH"
[[dependencies.rei_translation_expansion]]
modId = "roughlyenoughitems"
type = "required"
versionRange = "[26.3.824]"
ordering = "AFTER"
side = "CLIENT"
[[dependencies.rei_translation_expansion]]
modId = "neoforge"
type = "required"
versionRange = "[26.3,)"
ordering = "NONE"
side = "BOTH"
'''

def build(upstream,reference,output):
    if hashlib.sha512(upstream.read_bytes()).hexdigest()!=SHA:
        raise ValueError("Wrong pinned NeoForge archive")
    with zipfile.ZipFile(upstream) as z, zipfile.ZipFile(reference) as ref:
        metadata=tomllib.loads(z.read("META-INF/neoforge.mods.toml").decode("utf-8"))
        if metadata["license"]!="MIT" or not any(m["modId"]=="roughlyenoughitems" and m["version"]=="26.3.824" for m in metadata["mods"]):
            raise ValueError("Unexpected upstream metadata")
        names=[n for n in z.namelist() if n.startswith(NS) and n.endswith(".json")]
        if len(set(names))!=len(names):
            raise ValueError("Duplicate upstream entries")
        locales={Path(n).stem:load_strings(z.read(n)) for n in names}
        if locales["en_us"]!=load_strings(ref.read(NS+"en_us.json")):
            raise ValueError("English source differs from translated target")
    translations={p.stem:load_strings(p.read_bytes()) for p in (ROOT/"translations/26.3").glob("*.json")}
    checks=audit(locales,list(translations),translations)
    if not translations or checks["issues"] or any(r["missing_after"] for r in checks["locales"] if r["locale"] in translations):
        raise ValueError("Incomplete or invalid translated locale")
    parsed=tomllib.loads(META)
    if parsed["mods"][0]["modId"]!=MOD:
        raise ValueError("Metadata invalid")
    files={"META-INF/neoforge.mods.toml":META.encode("utf-8"),
           "pack.mcmeta":json_bytes({"pack":{"description":"REI Translation Expansion (Development)","min_format":[97,1],"max_format":[97,1]}}),
           "LICENSE":(ROOT/"LICENSE").read_bytes(),
           "META-INF/rei-translation-expansion-provenance.json":json_bytes({
               "upstream_sha512":SHA,"upstream_version":"26.3.824","minecraft":"26.3","loader":"neoforge",
               "development_only":True,"ai_assisted":True,"runtime_tested":False,
               "included_locales":{l:len(t) for l,t in translations.items()}})}
    for l,t in translations.items():
        files[NS+l+".json"]=json_bytes(t)
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(output) as z:
        if z.testzip() is not None or set(z.namelist())!=set(files):
            raise ValueError("Archive integrity failure")
        for l,t in translations.items():
            overlay=load_strings(z.read(NS+l+".json"))
            official=locales.get(l,{})
            if overlay!=t or set(overlay)&set(official) or set(locales["en_us"])-set(official|overlay):
                raise ValueError("Overlay validation failed")
    print(json.dumps({"jar":str(output),"sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
                      "locales":{l:len(t) for l,t in translations.items()},
                      "static_validation":"PASS","runtime_validation":"NOT_TESTED"},indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("upstream",type=Path)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    build(a.upstream,a.reference,a.output)
