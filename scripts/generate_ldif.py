#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Generate LDAP schema LDIF files from the registry.

Usage: scripts/generate_ldif.py [OUTPUT_DIR]   (default: build/ldif)

Each feature arc (<PEN OID>.1.<feature>) that has "ldif" becomes one file.
Run validate.yaml's checks first: this script assumes the JSON matches the schema.
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LDIF_ATTRIBUTE = {"attributeType": "attributeTypes", "objectClass": "objectClasses"}
ARCS = {"arc"}


def quote(value):
    return "'" + value.replace("\\", "\\5C").replace("'", "\\27") + "'"


def oid_list(names):
    return names[0] if len(names) == 1 else "( " + " $ ".join(names) + " )"


def definition(entry):
    ldap = entry["ldap"]
    lines = [f"NAME {quote(entry['name'])}", f"DESC {quote(entry['description'])}"]
    if entry["status"] == "obsolete":
        lines.append("OBSOLETE")
    if "sup" in ldap:
        lines.append(f"SUP {ldap['sup']}")
    if entry["type"] == "attributeType":
        for key in ("equality", "ordering", "substr", "syntax"):
            if key in ldap:
                lines.append(f"{key.upper()} {ldap[key]}")
        if ldap.get("singleValue"):
            lines.append("SINGLE-VALUE")
    else:
        lines.append(ldap["kind"])
        for key in ("must", "may"):
            if key in ldap:
                lines.append(f"{key.upper()} {oid_list(ldap[key])}")
    if "origin" in ldap:
        lines.append(f"X-ORIGIN {quote(ldap['origin'])}")
    attribute = LDIF_ATTRIBUTE[entry["type"]]
    body = "".join(f"\n  {line}" for line in lines)
    return f"add: {attribute}\n{attribute}: ( {entry['oid']}{body} )\n-\n"


def sort_key(entry):
    return [int(part) for part in entry["oid"].split(".")]


def generate():
    """Return {file name: content}."""
    files = {}
    registry = json.loads((ROOT / "pen.json").read_text(encoding="utf-8"))
    for pen in registry["pens"]:
        path = ROOT / pen["assignments"]
        entries = sorted(json.loads(path.read_text(encoding="utf-8"))["assignments"], key=sort_key)
        definitions = [e for e in entries if e["type"] not in ARCS]
        unsupported = [e["oid"] for e in definitions if e["type"] not in LDIF_ATTRIBUTE]
        if unsupported:
            sys.exit(f"cannot generate LDIF for: {', '.join(unsupported)}")
        written = set()
        for feature in (e for e in entries if "ldif" in e):
            name = feature["ldif"]
            if name in files:
                sys.exit(f"duplicate LDIF file name: {name}")
            members = [e for e in definitions if e["oid"].startswith(feature["oid"] + ".")]
            if not members:
                sys.exit(f"{feature['oid']}: no definitions for {name}")
            written.update(e["oid"] for e in members)
            files[name] = "dn: cn=schema\nchangetype: modify\n" + "".join(map(definition, members))
        missing = [e["oid"] for e in definitions if e["oid"] not in written]
        if missing:
            sys.exit(f"not included in any LDIF file: {', '.join(missing)}")
    return files


def main():
    output = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "ldif")
    files = generate()
    output.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (output / name).write_text(content, encoding="ascii")
        print(output / name)


if __name__ == "__main__":
    main()
