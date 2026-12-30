#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["jsonschema==4.25.1"]
# ///
"""Validate pen.json and the assignment files.

Usage: uv run scripts/validate.py
"""

import json
import pathlib
import re
import sys

from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parent.parent
errors = []


def unique_keys(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError(f"duplicate key in {keys}")
    return dict(pairs)


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def check(path, data, schema):
    found = list(Draft202012Validator(schema).iter_errors(data))
    errors.extend(f"{path}: {e.json_path}: {e.message}" for e in found)
    return not found


def main():
    schema = load("schemas/pen.schema.json")
    Draft202012Validator.check_schema(schema)
    registry = load("pen.json")
    if not check("pen.json", registry, schema):
        sys.exit("\n".join(errors))

    file_schema = {"$ref": "#/$defs/assignmentFile", "$defs": schema["$defs"]}
    # Arc for each type (regex, relative to the PEN OID)
    branches = {
        "attributeType": r"1\.\d+\.1",
        "objectClass": r"1\.\d+\.2",
        "matchingRule": r"1\.\d+\.3",
        "ldapSyntax": r"1\.\d+\.4",
        "nameForm": r"1\.\d+\.5",
    }

    listed = [p["assignments"] for p in registry["pens"]]
    if len(listed) != len(set(listed)):
        errors.append("pen.json: duplicate PEN")
    for path in (ROOT / "oid").glob("*/assignments.json"):
        path = path.relative_to(ROOT)
        if path.as_posix() not in listed:
            errors.append(f"{path}: not listed in pen.json")

    for pen in registry["pens"]:
        root, path = pen["oid"], pen["assignments"]
        if root != f"1.3.6.1.4.1.{pen['number']}" or path != f"oid/{root}/assignments.json":
            errors.append(f"pen.json: PEN {pen['number']}: number, oid and assignments do not match")
            continue
        data = load(path)
        if not check(path, data, file_schema):
            continue
        oids, names = {root}, set()
        for a in data["assignments"]:
            oid, name = a["oid"], a["name"].lower()
            if oid in oids:
                errors.append(f"{path}: duplicate OID {oid}")
            if name in names:
                errors.append(f"{path}: duplicate name {a['name']}")
            oids.add(oid)
            names.add(name)
        for a in data["assignments"]:
            oid = a["oid"]
            if not oid.startswith(root + "."):
                errors.append(f"{path}: {oid} is outside {root}")
            elif oid != f"{root}.1" and not oid.startswith(f"{root}.1."):
                errors.append(f"{path}: {oid}: only {root}.1 is defined")
            elif oid.rsplit(".", 1)[0] not in oids:
                errors.append(f"{path}: parent of {oid} is not registered")
            branch = branches.get(a["type"])
            if branch and not re.match(rf"{re.escape(root)}\.{branch}\.", oid):
                errors.append(f"{path}: {a['type']} {oid} is in the wrong branch")

    if errors:
        sys.exit("\n".join(errors))
    print("OK")


if __name__ == "__main__":
    main()
