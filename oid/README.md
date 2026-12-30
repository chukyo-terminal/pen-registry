# OID management

## Numbering scheme

```
1.3.6.1.4.1.<PEN>
│
├── 1    directory
│   ├── 1    affiliation
│   ├── 2    membership
│   ├── 3    roleRelation
│   ├── 4    externalAccount
│   └── <feature>    one number per feature, divided by kind below
│       ├── 1    attributeTypes
│       ├── 2    objectClasses
│       ├── 3    matchingRules
│       ├── 4    ldapSyntaxes
│       └── 5    nameForms
│
└── 2 and up    undecided
```

## How to assign

1. Add an entry to `<PEN OID>/assignments.json`. Give a new definition an unused number under the matching arc. LDAP definitions use `1.<feature>.<kind>.<sequence>`.
2. The parent OID must also be registered.
   - LDAP definitions also need `ldap` (`syntax`, `kind`, `may` and so on). `description` becomes `DESC`.
   - A new feature arc needs `ldif`, the name of the generated file.
3. Never reuse an assigned OID for another purpose. When it is no longer used, set `status` to `deprecated` or `obsolete` and keep the entry.
4. Open a pull request and check that validation passes.
