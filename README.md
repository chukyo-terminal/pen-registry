# CuT PEN Registry

[![License](https://img.shields.io/github/license/chukyo-terminal/pen-registry)](LICENSE)
[![validate](https://github.com/chukyo-terminal/pen-registry/actions/workflows/validate.yaml/badge.svg)](https://github.com/chukyo-terminal/pen-registry/actions/workflows/validate.yaml)

A registry of the PEN (Private Enterprise Number) and OIDs used by Terminal (CuT), a programming club at Chukyo University.

| PEN | OID | Assignments |
| --- | --- | --- |
| 66696 | `1.3.6.1.4.1.66696` | [oid/1.3.6.1.4.1.66696](oid/1.3.6.1.4.1.66696/) |

The PEN can be verified in the [IANA registry](https://www.iana.org/assignments/enterprise-numbers/).

- [`pen.json`](pen.json): PENs we hold
- [`oid/`](oid/): OID numbering scheme and assignments
- [`schemas/pen.schema.json`](schemas/pen.schema.json): JSON format
- [`scripts/validate.py`](scripts/validate.py): validation run in CI (`uv run scripts/validate.py`)
- [`scripts/generate_ldif.py`](scripts/generate_ldif.py): LDAP schema generator

## Generating LDIF

`assignments.json` is the source of the LDAP schema definitions. Change them here, then generate the files (requires [uv](https://docs.astral.sh/uv/)):

```sh
uv run scripts/generate_ldif.py  # writes to build/ldif/
```

## License

[CC0 1.0 Universal](LICENSE)
