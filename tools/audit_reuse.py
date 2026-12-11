#!/usr/bin/env python3
"""Compare exact source strings and missing locale entries across pinned upstream versions."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import zipfile
from audit import NS, load_strings, placeholders

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--audit",type=Path,required=True)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--translations",type=Path,default=Path("translations/26.3"))
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    with zipfile.ZipFile(a.reference) as z:
        en=load_strings(z.read(NS+"en_us.json"))
    translations={f.stem:load_strings(f.read_bytes()) for f in a.translations.glob("*.json")}
    data=json.loads(a.audit.read_text(encoding="utf-8-sig"))
    result=[]
    for target in data["matrix"]:
        row={k:target[k] for k in ("minecraft","loader","upstream_version","sha512")}
        try:
            jar=a.cache/(target["sha512"]+".jar")
            if hashlib.sha512(jar.read_bytes()).hexdigest()!=target["sha512"]:
                raise ValueError("archive hash mismatch")
            with zipfile.ZipFile(jar) as z:
                names=set(z.namelist())
                english=load_strings(z.read(NS+"en_us.json"))
                details=[]
                for locale,strings in sorted(translations.items()):
                    official=load_strings(z.read(NS+locale+".json")) if NS+locale+".json" in names else {}
                    missing=set(english)-set(official)
                    valid={k for k in missing if k in strings and en.get(k)==english[k]
                           and placeholders(english[k])==placeholders(strings[k]) and strings[k].strip()}
                    details.append({"locale":locale,"official":len(set(english)&set(official)),
                                    "reuse":len(valid),"remaining":len(missing-valid),
                                    "missing_keys":sorted(missing-valid)})
                row.update(english_keys=len(english),locales=details,
                           full_locales=sum(d["remaining"]==0 for d in details),
                           reusable_entries=sum(d["reuse"] for d in details),
                           remaining_entries=sum(d["remaining"] for d in details),
                           license_evidence=target["evidence"]["license_status"],
                           runtime_status="NOT_TESTED")
        except Exception as exc:
            row["error"]=str(exc)
        result.append(row)
    summary={"pairs":len(result),"languages":len(translations),
             "audited_pairs":sum("error" not in r for r in result),
             "all_locales_complete_pairs":sum(r.get("full_locales")==len(translations) for r in result),
             "reusable_entries_across_pairs":sum(r.get("reusable_entries",0) for r in result),
             "remaining_entries_across_pairs":sum(r.get("remaining_entries",0) for r in result)}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps({"summary":summary,"matrix":result},indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":
    main()
