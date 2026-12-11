#!/usr/bin/env python3
"""Read only a verified upstream JAR; audit supplemental localization entries."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import zipfile

NS = "assets/roughlyenoughitems/lang/"
FORMAT = re.compile(r"%(?:\d+\$)?[-#+ 0,(<]*\d*(?:\.\d+)?[a-zA-Z%]|\{[A-Za-z_][A-Za-z_0-9]*\}|§[0-9a-fk-or]", re.I)

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate key: {key}")
        result[key] = value
    return result

def load_strings(raw):
    obj = json.loads(raw, object_pairs_hook=unique_object)
    if not isinstance(obj, dict) or any(not isinstance(v, str) for v in obj.values()):
        raise ValueError("Expected language string dictionary")
    return obj

def placeholders(value):
    return collections.Counter(FORMAT.findall(value))

def inspect_jar(jar, expected_sha512):
    digest = hashlib.sha512(jar.read_bytes()).hexdigest()
    if digest.lower() != expected_sha512.lower():
        raise ValueError("Upstream archive SHA-512 does not match the recorded release")
    with zipfile.ZipFile(jar) as z:
        names = [n for n in z.namelist() if n.startswith(NS) and n.endswith(".json") and "/" not in n[len(NS):]]
        if len(set(names)) != len(names):
            raise ValueError("Duplicate upstream language files")
        locales = {Path(n).stem: load_strings(z.read(n)) for n in names}
        meta = json.loads(z.read("fabric.mod.json")) if "fabric.mod.json" in z.namelist() else {}
    if "en_us" not in locales:
        raise ValueError("English reference missing")
    return locales, meta, digest

def audit(locales, codes, translations):
    english = locales["en_us"]
    report = []
    issues = []
    for code in sorted(set(codes) | set(locales) | set(translations)):
        official = locales.get(code, {})
        missing = set(english) - set(official)
        added = translations.get(code, {})
        good = set()
        for key, value in added.items():
            if key not in missing:
                issues.append(f"{code}: unknown or already official key {key}")
                continue
            if not value.strip() or placeholders(english[key]) != placeholders(value):
                issues.append(f"{code}: empty or token mismatch {key}")
                continue
            good.add(key)
        report.append({"locale":code, "english_keys":len(english), "official":len(set(english)&set(official)),
                       "missing_before":len(missing),"supplemental_valid":len(good),
                       "missing_after":len(missing-good)})
    return {"english_keys":len(english),"upstream_locale_files":len(locales),
            "locale_count":len(report),"missing_before":sum(r["missing_before"] for r in report),
            "valid_additions":sum(r["supplemental_valid"] for r in report),
            "missing_after":sum(r["missing_after"] for r in report),
            "issues":issues,"locales":report}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jar", type=Path)
    parser.add_argument("--sha512", required=True)
    parser.add_argument("--locales", type=Path, help="JSON array of Minecraft locale codes")
    parser.add_argument("--translations", type=Path, default=Path("translations/26.3"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    locales, meta, sha = inspect_jar(args.jar, args.sha512)
    codes = json.loads(args.locales.read_text(encoding="utf-8-sig")) if args.locales else list(locales)
    if not isinstance(codes, list) or not all(isinstance(c, str) for c in codes):
        raise ValueError("Locale list must be a JSON array of strings")
    translations = {p.stem:load_strings(p.read_text(encoding="utf-8-sig")) for p in args.translations.glob("*.json")}
    report = audit(locales, codes, translations)
    report.update(upstream_sha512=sha,upstream_version=meta.get("version"),upstream_license=meta.get("license"))
    body = json.dumps(report,ensure_ascii=False,indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k != "locales"},ensure_ascii=True,indent=2))
    if report["issues"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
