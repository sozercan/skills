# Measures and defaults

Taste is the difference between the source and these defaults. For each measurement: what it is,
the default a model would pick without guidance, and what a difference usually means. A rule comes from
a measurement whose value is consistent (about 80% or more) **and** differs from the default.

## Usage

| Measure (digest key) | Model default | A difference tells you |
| --- | --- | --- |
| Grammar: `top_level_verbs_pct`, `reused_leaf_verbs` | `noun verb` (cobra style) | verb-first (`kind create cluster`) or flat; how small the verb vocabulary is |
| Leaf depth | 2 | deep trees (3+) or flat (1) |
| Multi-word flag casing | kebab | snake or camel flags, or single-dash Go `flag` style |
| `long_with_short_pct`, the short letters | many shorts, ad hoc | shorts reserved for a fixed few, same letter everywhere |
| `local_per_command` | 3–5 | flag-heavy (kubectl: about 11) or minimal |
| Value placeholders | `string` (pflag type words) | `<angle>`, `UPPER`, `=default` (kubectl), `[HOST/]OWNER/REPO` |
| Help section order | Usage → Flags → Global Flags | Examples first, ALL CAPS headers, "Learn more" footer |
| `examples_pct` | about 30% | examples everywhere (kubectl 100%) or none (kind 0%) |
| Command and flag descriptions | Capitalized, no period | lowercase flags, periods, a median word count |
| Errors (`errors.*`) | `Error: <msg>` on stderr, exit 1, prints usage | `ERROR:` (kind), no prefix (gh), lowercase, a hint line, a did-you-mean, exit 2 for usage |
| Color (`color.*`) | color on a TTY, off when piped, respects NO_COLOR | none at all; color only on errors |
| Probes you add | table with headers; `-o json` | header case, relative times, empty-state text, JSON shape (array vs `{items: []}`), pager use |
| Prompts | `[y/N]` prompt; fails when non-interactive | needs `--yes`/`--confirm`; names the target; refuses with an exit code |

Probes worth adding by hand (`probe`), read-only only:

- list commands, piped / on a TTY / with `-o json` / with `-o yaml`, against an empty sandbox (shows the empty state)
- a command missing its required argument (usage error shape and exit code)
- `get <nonexistent>` (not-found error shape, exit code, hint)
- a destructive verb with a nonexistent target and stdin closed (refusal and confirmation text)
- `completion <shell>` and `version -o json` (presence of machine-readable output)

## Config / API

| Measure | Model default | A difference tells you |
| --- | --- | --- |
| Multi-word key casing | camel (k8s) | snake (Helm/Ansible style), kebab |
| `k8s_shape_pct`, top-level keys | apiVersion/kind/metadata/spec | flat config files; `status` written by users; `items` lists |
| Name suffixes | ad hoc | `…Ref` for references, `…Seconds` vs `time.Duration` strings, `…Selector`, `…Policy` |
| Enum value casing | mixed | PascalCase (k8s: `IfNotPresent`, `Always`), lowercase, UPPER |
| Bool fields vs string enum types | bools | enums instead of bools (k8s API conventions) |
| `named_first_key_pct` | maps keyed by name | lists of objects with `name` first (patchable, ordered) |
| Dash indentation | indented `- ` | flush with the parent key (kubectl / `yq` output style) |
| Quoted scalars, comments | quotes for safety; few comments | almost no quotes; documented values files |
| Go API: omitempty, pointer, `+optional`, doc comments | omitempty on everything | pointers mark optional, `+optional` markers, a doc comment on every field |
| Markers | none | `+kubebuilder:validation:*`, defaults and enums in markers rather than code |
| Conditions | custom status strings | `[]metav1.Condition` with type/status/reason/message |

## Architecture

| Measure | Model default | A difference tells you |
| --- | --- | --- |
| Layout share, `internal_pct` | `cmd/` + `pkg/` | `internal/` everywhere, flat root packages, `apis/` split |
| Layers, fan-out, fan-in top | shallow | the core packages everything imports; how deep the stack is |
| Grab-bag packages | `util`, `common` | none at all (a strong rule), or one tolerated |
| Interfaces: methods, `implemented_in_same_package_pct` | fat interfaces next to the implementation | 1-method interfaces declared by the consumer |
| Constructors: params, variadic, return error | `New(cfg Config) (*T, error)` | functional options, no error return, returns an interface |
| Error messages | `failed to X: %w`, capitalized | `"<verb>ing X: %w"`, lowercase, sentinels + `errors.Is`, typed errors |
| `context_first_pct`, Background outside main | ctx first | contexts stored in structs; Background in libraries |
| Globals, `init()` | few | flag/registry globals, init registration |
| Func length, one-letter receivers | 20–40 lines; one-letter receivers | very short functions; descriptive receivers |
| Doc comments on exported names | sometimes | always (golint-strict) or rarely |
| Concurrency | goroutines + WaitGroup | errgroup, channels as ownership, mutexes in structs |
| Logging | `log`/`slog` | logr/klog with structured keys; a logger passed in vs global |
| Tests | testify + table-driven | stdlib + go-cmp, fakes over mocks, golden files, `t.Parallel` |
| History: co-change | n/a | real module boundaries: packages that always change together are one module |
| History: commit style | n/a | conventional commits, sign-off, subject length (for the process part of taste) |

For non-Go code, answer the same questions by reading: where interfaces/protocols live and how big
they are, how objects are constructed, how errors are raised and wrapped, where state lives, how tests are
written. Count across at least 10 instances before writing a rule, and mark the numbers `≈`.

## Reading review comments

`reviews.jsonl` rows by `OWNER`/`MEMBER`/`COLLABORATOR` are the maintainers' taste. Look for repeated
requests ("wrap this error", "don't export", "use an enum", "add an example to help"). A request
repeated across 3 or more PRs is a rule candidate even when the code is not yet consistent; mark it
`[reviews n=…]`.
