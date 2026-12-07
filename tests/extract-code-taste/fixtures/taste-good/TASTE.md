# Taste · fixture

```text
Source:  fixture CLI 1.2.3 + fixture repo; usage, config
Feels:   terse, verb-first, every error points at help
Usage:   - Grammar `<noun> <verb>` with 2 verbs (list, delete) [2/2 leaves]
         - Errors `error: <lowercase>` on stderr, then `Run '<tool> --help' for usage.`; exit 2 [4/4 probes]
         - Short flags only for -A -o -q -y, same letter everywhere [100%]
Config:  - List items are objects with `name` first [5/5 items]
         - Enums PascalCase (`IfNotPresent`), durations as strings (`30s`) [3/3]
         - Optional fields are pointers or omitempty with `+optional` [4/5 fields]
Avoid:   color when piped, maps keyed by name, bool fields where an enum fits
Swaps:   none
By eye:  none
```

## Pieces

- [Help · root](usage/help-root.txt)
- [Error · unknown flag](usage/error-flag.txt)
- [Signature · list then delete](usage/signature.txt)
- [Application · gadget list](usage/application.txt)
- [Resource · gadget](config/resource.yaml)
- [Lists · named items](config/lists.yaml)
- [Signature · spec and status](config/signature.yaml)
- [Application · sprocket](config/application.yaml)
