# Using this repo as an index

This directory answers "which Rust crate should I use?" from two sources:

- `awesome-rust.md`, a copy of [Awesome Rust](https://github.com/rust-unofficial/awesome-rust),
  a list of Rust projects chosen by its curators.
- The popular crates that list does not have, such as `serde`. They are added
  automatically when at least 100 other projects on crates.io use them directly.

**Everything in `index/` is generated: regenerate it, never hand-edit it.**

`AGENT-PROMPT.md` says all of this in one self-contained page, for pasting to
an agent that does not have the repo yet.

## There are two tools here

**`tools/rustgraph.py` — this document.** Which crate should I use? It indexes
the curated list and more than 1,000 popular crates it does not have, with
categories, crates.io download counts and a dependency graph.

**`repograph/` — see `repograph/README.md`.** How does this code work? It
indexes *any* Rust checkout: symbols, docs, references, and the verified
examples from doc comments. It shares no code with `tools/` and can be split
into its own repository whenever that is worth doing.

**`graph.py` at the root is the front door over both.** `use "<need>"` chains
them: the index picks candidate crates, the indexer opens each one from the
local cargo registry, and out comes verified working code. Neither engine can
do that alone, and neither was changed to allow it -- both keep their own entry
points and their own gates.

```bash
python graph.py use "parse a toml file"
```

They answer different questions and are honest about different things.
`rustgraph` picks a crate; `repograph` explains one. Neither pretends to
certainty it has not measured: `rustgraph` reports 50% top-1 against 70%
top-3, and `repograph` reports that searching it is no better than ripgrep and
that its verified doc examples are the part that is not a guess.

## Query it

```bash
python tools/rustgraph.py ask "async http client"
```

Also: `cat "<category path>"` (a category's members are mutual alternatives),
`node <name|crate>` (everything known about one project), `dag` (dependency
strata and which projects are most load-bearing), `recipe [name]`,
`stack <crate>`, `features <crate> [what]`, `example <crate>`, `stats`.

```bash
python tools/rustgraph.py stack axum
```

`stack` answers the half of the question a category cannot: not "which crate",
but "what comes with it", plus what the crate **requires** versus what is
feature-gated. It is derived from the dependency graph rather than authored — two crates that share a Cargo.toml co-occur, and **lift** corrects for
ubiquity, so it reports `tonic`+`prost` and `axum`+`tower-http` rather than
`everything`+`serde_json`. `ask` shows the same for its leading answer.

```bash
python tools/rustgraph.py recipe cli
```

Recipes are stacks per archetype — cli, web-service, tui, parser, data,
http-client, wasm — in `tools/recipes.json`. They are the one **hand-authored**
thing here, so every crate they name is resolved against the index on each run: a
name that is stale, mistyped or invented prints `NOT IN THIS INDEX` rather than
passing as advice. Each step leads with the *role* ("Argument parsing") and the
crate second, because the role is the durable half.

`ask`'s BEST MATCHES and each `recipe` step say where they come from:
`awesome-rust.md:<line>` for the list, or `NOT IN AWESOME RUST` with the number of
projects that use the crate. **Other blocks do not**: `cat`, `stack`, `dag`,
`features`, `example`, and `ask`'s own OTHER OPTIONS and COMMONLY USED WITH.

**How `ask` ranks.** Two rankings are made separately and combined by place,
because their scores do not compare.

*By words*, over every project: name, description, keywords and categories. Rare
words count for more, matching more of the question counts for more, and so does
the number of projects that use the crate directly. Downloads would be the wrong
measure here, since they are led by helper crates nobody picks by hand.

*By category*, over the list only. In a hand-curated list the taxonomy carries
more signal than the prose — matching names alone lets "async" drag in
async-std, async-dropper and async-graphql on nothing but string overlap. Beyond
the category names, each category also carries the vocabulary its members are
*described* with, aggregated over its whole subtree; that is what lets
"serialization" reach Encoding, whose name never says the word. It carries their
**crates.io keywords and categories** too — author-assigned synonyms and a second
taxonomy — which is what lets "orm" reach
Database / ORM, and "parallelism" reach Concurrency. None of those words appear
in `awesome-rust.md`. Adoption then orders the results, but only *within* the
categories that matched: counted globally, clap's billion downloads win
"terminal ui" on fame alone.

**How hard adoption pushes is a swept constant, not a guess.** Set too high, fame
beats intent — `core-foundation`, a macOS-only binding with 411M downloads, won
"cross platform gui" over `iced`, which is described verbatim as one, and
"random number generator" returned shlex with `rand` sixth. Set too low, obscure
crates win on wording alone. `POP_WEIGHT` sits on a plateau measured over a
34-query set.

A crate's *name* counts toward a query only when it is not an also-ran in its own
category. That is what separates "read a config file" — where `config` leads
Libraries/Configuration and naming it means it — from "websocket server", where
the `websocket` crate is outdownloaded 110x by tungstenite and the words are
plainly a capability, not a brand.

**Dormancy.** Downloads are cumulative and never decay, so a crate that was
popular and then stopped outranks its living replacement forever — `rust-crypto`
last shipped in 2016, is RUSTSEC-flagged, and answered a query about AES
encryption. Results not published for three years or more are marked `DORMANT`
with the date, measured against the dump snapshot rather than today's clock so
regeneration stays byte-identical.

It is **shown, not ranked on**: discounting adoption by staleness was swept and
traded misses rather than fixing them, so the tool reports the fact and lets the
reader weigh it.

The category ranking counts half as much as the word ranking. The settings were
swept in 648 combinations on 90 open questions, and the best one put only
two more right answers in the top three than the values chosen beforehand, so
those were kept.

**Confidence.** `CONFIDENCE high` means both rankings have the first answer in
their top three, and it matches at least two thirds of the question's words. On
the 90 questions used to set that rule, 15 were rated high: the first answer was
right for 13 of them, and a right one was in the top three for all 15. On the 40
sealed questions only 2 were rated high; the first answer was wrong for both, and
a right one was in the top three for both. So read `high` as "the answer is among
the first three", and `LOW` as the normal case. A guessed name is always LOW.

## Regenerate it

```bash
cargo run
```

Two stages, each printing its own numbers:

| Stage | Reads | Writes |
|---|---|---|
| `extract` | `awesome-rust.md` | `index/entries.jsonl` |
| `graph` | entries | `index/nodes.jsonl`, `index/edges.jsonl`, `index/categories.json` |

Run one alone with `cargo run -- extract` or `cargo run -- graph`. Neither uses
the network. `python tools/update.py` refreshes everything: the list, this index
and the crates.io data. `.github/workflows/update.yml` does the same once a month
and opens a pull request.

## What's committed

Tracked: everything an agent needs on a fresh clone, with no network access and
no build — the list-derived artifacts (`entries.jsonl`, `nodes.jsonl`,
`edges.jsonl`, `categories.json`) and the crates.io-derived ones
(`crate-identity.json`, `popular.jsonl`, `users.json`, `downloads.json`, `dep-edges.jsonl`, `dag.json`,
`crate-vocabulary.json`, `crates-provenance.json`). About 12MB in total.

Every tracked artifact regenerates byte-identically **from the same list and
the same dump snapshot**, so a re-run leaves a clean tree. A newer dump will
legitimately dirty it — that is what `crates-provenance.json` is for. They are
pinned to LF in `.gitattributes`; without that, autocrlf rewrites them on
checkout and every regeneration shows a whole-file diff.

## The three gates

**Accounting — catches parsing drift.** `extract` enforces, and exits non-zero on:

```
entries + labels == every "* " bullet in awesome-rust.md outside the TOC
                    (2135 + 249 == 2384)
```

Every bullet must be exactly one of the two. Fenced code blocks are skipped, so a
`* ` in a sample never counts. A mismatch means parsing has drifted, and the run
fails rather than writing a plausible-looking wrong file.

**Staleness — catches an index older than the list.** CI rebuilds the
list-derived artifacts and fails on any difference.

> **If that fails after a change to `awesome-rust.md`**, the index is simply out
> of date. Run `cargo run` and commit the resulting `index/` diff.

**Answers — catches the query surface regressing.** `tools/selftest.json` records
what "the index works" means: queries with their expected top crate, confidence
verdicts, one query that must find no category at all, each recipe's
resolved/uncovered counts, graph affinities, runtime constraints, feature
lookups, dormant crates, and how an example is lifted out of a README.

**Runtime constraints.** `ask` and `stack` report when a crate pins an async
runtime, three ways, because Cargo's `optional` flag alone misleads: axum gates
tokio behind a feature that `default` turns on, so calling it merely optional
tells you that you have a choice you do not have. Only a dependency that is
optional *and* outside the default-feature closure is genuinely opt-in — `lettre`
is, `axum` is not. Worth knowing: **no crate in this index requires both tokio
and async-std**, so there is no conflict detector here; it would never fire.

```bash
python tools/rustgraph.py selftest
```

> **If `selftest` fails**, decide which happened. A ranking change you did not
> intend is a bug. A newer list or a fresher crates.io dump legitimately moving
> an answer is not — update `tools/selftest.json` in the same commit and say why.

CI rebuilds only the list-derived artifacts. The crates.io ones need a 2.9GB
dump, so they are refreshed deliberately by running `tools/crates_deps.py`, not on
every push.

## Model

**Nodes** are projects, one per URL. A project listed under several categories is
*one* node carrying every `category_path` — that span is signal (`wtx` is a
Postgres client *and* an HTTP client *and* a WebSocket library), not duplication.

**Categories** come from the list's own heading and bullet-group structure.
Membership of a category *is* the "these are alternatives" relation, so it is
stored as a member list rather than N² edges.

A bullet is a **category label**, not a project, when it has no ` - ` description —
`* [Vulkan](https://www.vulkan.org/)` and `* AWS [[aws](.../keywords/aws)]` name
technologies to group under. A bullet with a description is a project even when it
also has children (`* [Cargo](https://crates.io/) - the Rust package manager`).

## Cargo features

```bash
python tools/rustgraph.py features reqwest json
```

Choosing the crate is half the answer. `cargo add reqwest`, call `.json()`, and
it does not compile — that lives behind a feature. `features` reports what is on
by default, what to opt into, and the exact Cargo.toml line.

**Implicit features matter as much as declared ones.** Cargo creates a feature
per optional dependency, so `chrono`'s `serde` feature appears in no features map
anywhere — it exists only because chrono optionally depends on serde. Recovering those needs every optional dependency,
not just the ones indexed here.

Cargo internals (`__tls`, weak-dep `foo?` syntax) are filtered out as noise.

```bash
python tools/rustgraph.py example reqwest
```

`example` prints the crate's own starting example, word for word from its README,
with its runtime constraint. It reads the copy cargo has already downloaded to
this machine: nothing is bundled here, because each README belongs to its crate
and carries that crate's license. When there is no copy it says so and points to
docs.rs. Some READMEs have no example at all; `clap` is the notable one.

## Dependency data

```bash
python tools/crates_deps.py <db-dump.tar.gz>   # then: rustgraph.py dag --write
```

`awesome-rust.md` cannot supply crate identity, adoption, or dependencies. The
[crates.io database dump](https://static.crates.io/db-dump.tar.gz) can. It is
~2.9GB compressed and far larger unpacked, so it is streamed twice out of the tarball
and filtered to our nodes — nothing is ever unpacked to disk.

`python tools/rustgraph.py stats` prints how many crates and dependencies that
gives, and `index/crates-provenance.json` records which dump snapshot the
committed artifacts came from.

Identity is resolved by descending confidence, because one repo usually publishes
many crates (`tokio-rs/tokio` also ships tokio-util, tokio-stream, …):

| Source | Confidence |
|---|---|
| `readme` — crates.io link or badge in the list | high |
| `repo-exact` — crate named after the repo | high |
| `repo-alias` — conventional alias (`curl-rust` → `curl`) | high |
| `repo-downloads` — no name match, took the most downloaded | **low** |

`ask` marks the low-confidence ones with `?` and `UNVERIFIED`.

Some projects have moved to another GitHub owner since their crate was
published, so the two addresses no longer match. `tools/moved.json` holds the
moves that GitHub itself confirmed. A matching name is not proof: of 233 such
matches only 54 were the same project (`warp` on crates.io is a web framework,
and Warp in the list is a terminal).

`rustgraph.py dag` uses **normal dependencies only**. Dev-dependencies are not
runtime edges and they close cycles — serde dev-depends on serde_json, which
depends on serde — which fuses the graph into one component and makes every
transitive-dependent count saturate at the same value. Pass `--with-dev` to see
that for yourself.

## Measured accuracy

`selftest` is a gate, not a score. It asserts the exact answers the ranking was
tuned to give, so it can only ever report the tuning set -- it says the tool has
not regressed, never that it is good. `python tools/rustgraph.py eval` reports
the other thing, against questions in `tools/eval/held-out.json` that are kept
apart. Right answers out of 40 in the sealed half of the December 2026 set, which
was run once, after everything was final:

| | first | top three | anywhere |
|---|---|---|---|
| 0.1.0, the list and the category ranking | 14 | 17 | 24 |
| 0.2.0, with popular crates and both rankings | **20** | **28** | **33** |

An agent that had never seen this tool wrote those questions and their accepted
answers, so the answers are its judgment.

**Read the top three, not the first.** Scanning three costs nothing and turns 20
right answers into 28.

**It matches words, not meaning.** "Open a window and receive keyboard input"
misses `winit`, whose description says none of that. That is what the remaining
misses have in common.

Do not tune against these questions. All of them have been read by now, so an
honest measurement of the next ranking change needs new ones, written by someone
who has not seen the tool and not run until after the change is final.

## Tried and rejected

Six plausible improvements were measured and not kept. They are recorded
here because every one of them looks obviously correct until you measure it, and
because a later reader who has the same idea should start from the number rather
than rebuild it. The numbers in this section come from
the August 2026 data, when the index held only the list, with 1,702 projects,
and only the category ranking.

**Ecosystem clustering.** The affinity graph does not cluster: one 134-node
component at lift >= 2, still one 35-node blob at lift >= 8. 135 crates with
partners is too small and too dense for community detection to mean anything.

**Mining crate READMEs.** The dump carries a crates.io description for every
resolved crate and README text for 93% of them — 1,218,775 words against the
17,555 in the curated one-liners, a 69x larger corpus. Extracting it changed
nothing. On a 16-query evaluation, no-extraction, description-only, and
description-plus-README-terms all scored **14/16**. README terms trade one answer
for another rather than adding any: they fix "persistence layer" and break
"REST API", which starts returning an Elasticsearch client whose README says REST
a great many times. Frequency alone surfaces "contributing" and "documentation";
IDF alone surfaces contributor names; whitelisting against curated vocabulary
fixes both and still does not help.

**Matching the parts of compound keywords.** A quarter of crates.io keyword
entries are compound — `lock-free`, `no-std`, `data-structures` — and a compound
never equals a single query token, so they are invisible to matching. `crossbeam`
carries the keyword `lock-free` and still loses "lock free data structures".
Splitting compounds into their parts scored **22/27 against 25/27 for leaving
them alone**, at every weight tried. Compounds are compound because the whole is
more specific than the parts: split `command-line-utilities` and you get a crate
that answers every CLI question. Matching the compound as a joined phrase is
worse still — `yukikaze` spells its keyword `http-client` where `reqwest` spells
it `http` and `client`, so a phrase bonus rewards the obscure crate for
punctuation, and "async http client" started returning yukikaze.

**Expanding retrieval over the dependency graph.** The most promising idea
here and the most thoroughly wrong. `ask` is purely lexical: a project is found
by words in its blurb, its keywords and its category. The dependency graph --
5,807 runtime edges, and `affinity()` already lift-corrected -- feeds `stack`
and `recipe` and never touches retrieval at all. Nothing in `rayon`'s text says
"cpu cores", but the manifests know which crates get used for that. So: take
the top lexical matches as seeds, lift what they are built alongside.

The reachability ceiling is genuinely high. Of 18 held-out misses whose answer
is in the list, an acceptable crate sits one hop from a lexical seed for 15 of
them over affinity at support 1, and 14 over raw `kind=0` edges. Only one is
unreachable. On that basis it was built.

It does not work, and 48 swept configurations say so with one voice: **every
setting that keeps the tuning set at 26/26 leaves held-out top-1 exactly
unchanged, and every setting that gains breaks the tuning set.** The two never
co-occur. That is the signature of noise that sometimes lands right, not of
information being added.

The reason is precision, not reach. A seed has 100-260 affinity neighbours, so
the boost touches a median of **182 projects -- 11% of the index -- to find one
right answer**, and lift does not separate the one from the other 181. High
recall at 0.5% precision cannot rank. Hub damping does not save it: dividing by
raw degree deletes the pass entirely (the boost lands three orders of magnitude
under a lexical score of 72), and damping against the median degree merely
restores the noise at a usable scale.

Anyone retrying this needs a mechanism that narrows, not one that reaches --
edge weights that discriminate between a seed's neighbours, rather than a
uniform hop.

**Preferring Libraries over Applications.** The list separates 772 libraries
from 631 applications, and several wrong answers are CLI programs where a
library was wanted -- "match text with a pattern" returns `ripgrep`, "watch a
directory for changes" returns `cargo-watch`. Damping applications looks like
free accuracy and is not: only 2 of 24 held-out misses are applications, and
neither has the right library anywhere below it in the same results. It would
fix nothing and would bury the cases where an application IS the answer.

**Re-filing the signal-free categories.** The obvious next inference from the
above — `scraper` sits in `Web programming/Miscellaneous`, so fix the category —
does not survive measurement either. Only 73 projects (4.3%) sit in such
categories, and the diagnosis was wrong: `scraper` failed a query for web
scraping because the *broad parent* `Web programming` anchored it and popular
siblings inherited the score, not because its own leaf was named Miscellaneous.

What fixed it was keyword rarity, and no authoring at all. `scraping` is held by
one crate in this index; `web` is held by forty. Weighting a keyword match by how
many crates share it moved `scraper` from outside the top eight to fourth, and
made `ask "html scraping selectors"` return it first.

The generalisation across all three: reach for the derived signal before the
authored one, and measure the diagnosis before acting on it. Twice here the
obvious cause was not the real one.

## Known limits — read before trusting output

1. **Hundreds of listed projects have no crate name.** Those are applications,
    non-Rust resources, and projects not published to crates.io. They still rank
    and cite correctly, they just have no dependencies or downloads.
2. **Names marked `?` / `UNVERIFIED` are guesses.** Confirm on crates.io before
    running `cargo add` on one.
3. **It matches words, not meaning.** When the results look unrelated, ask again
    in the words the crate would use to describe itself.
4. **Popular does not mean good.** The added crates were counted, not reviewed,
    and helper crates such as `tempfile` can rank high on a common word.
5. **Dependencies on crates outside this index are not edges here.**
6. **Multi-concept queries surface the dominant concept only.** "async http client
    with rustls" returns HTTP clients; `rustls` needs its own query.
7. **The data is a snapshot.** Check `crates-provenance.json` for its date.
