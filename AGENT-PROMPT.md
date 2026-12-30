# Rust crate index — how to use it

Paste this whole file to an agent that needs to pick Rust crates.

---

This repo is a queryable index of the `awesome-rust` curated list (over 2,000 Rust
projects) and more than 1,000 popular crates that list does not have. Instead of grepping a list of over 2,000 lines, ask it what to use and
get back crates with real adoption numbers and exact source citations.

## Get it

```bash
git clone https://github.com/Blobicue/rust-index.git
cd rust-index
python tools/rustgraph.py ask "async http client"
```

Python 3, stdlib only. No install, no network, no build: the index is committed,
so a fresh clone answers immediately. `cargo` is needed only to regenerate it.
If `python` is not on your PATH, try `py` or `python3` — on Windows it varies.

Already have a checkout? The commands below run from its root; ignore the clone.

Read `AGENTS.md` in the repo root for the full reference.

## Commands

```
ask <query>          rank projects for a need, with alternatives + install line
cat "<path>"         list a category (its members are mutual alternatives)
node <name|crate>    everything known about one project (JSON)
recipe [name]        archetype stacks (see list below)
stack <crate>        what a crate is really built alongside (from dep graph)
features <crate> [x] which Cargo feature to turn on, and the Cargo.toml line
example <crate>      the crate's own starting example, if cargo has it here
dag                  dependency strata and most load-bearing crates
stats                index shape
selftest             verify the index still answers correctly
eval                 measure retrieval on held-out queries (never fails)
```

Recipes: `cli`, `web-service`, `tui`, `parser`, `data`, `http-client`, `wasm`.

## What it knows

Projects, categories, crates.io names, download counts, features, and which
crates depend on which. `python tools/rustgraph.py stats` prints the counts.

Results come from two places, and each one says which:

- `awesome-rust.md:<line>`: chosen by the curators of the Awesome Rust list.
- `NOT IN AWESOME RUST`: added automatically, because at least 100 other projects
    use it directly. Nobody reviewed it.

## Rules

- **Check `CONFIDENCE`.** `high` means two different rankings agree and most of
    your words matched. That is rare. A right answer was in the
    top three all 17 times it appeared in 130 questions, 90 of which were used to set the
    rule. `LOW`
    is the normal case: compare the top three. `NO MATCH` (exit 1) means nothing
    scored at all.
- **Cite, don't assert.** `ask`'s best matches and `recipe` steps carry
    their source — quote it. Other blocks (`stack`, `cat`, `features`,
    `example`, and ask's own alternatives list) do not cite; do not invent one.
- **Never hand-edit anything in `index/`.** It is generated. Regenerate it with
    `cargo run`.
- **Never run a `cargo add` marked `UNVERIFIED` or `?` without checking
    crates.io first.** Those names come from the repository, not from crates.io.
    They are wrong whenever repo and crate names
    differ: `curl-rust` ships `curl`.
- **Query capabilities, not brands**: "http client", "argument parsing",
    "terminal ui". Naming a crate outright also works, but only when the name is
    the whole query — `wgpu` finds wgpu, while `websocket server` is read as a
    capability, which is what you want.
- **`ask` returns alternatives, not a set.** The results share a category and
    compete with each other. Install one, not all of them.
- **Heed `DORMANT`.** A result marked so has not published in three years or
    more; downloads are cumulative, so a dead crate keeps its popularity. Check
    it is still maintained before depending on it.
- **Read the top three, not just the first.** On 40 questions never used for
    tuning, the first result was right for 20, a right one was in the top three
    for 28, and it was returned somewhere for 33.
- **Use a crate's likely words.** This matches words, not meaning. If the results
    look unrelated, ask again the way a crate would describe itself.

## Known limits

- Hundreds of listed projects have no crate name: applications, resources, and
    anything never published to crates.io. They still rank and cite correctly.
- Multi-concept queries return the dominant concept only. "async http client with
    rustls" gives HTTP clients; query `rustls` separately.
- Download counts are a snapshot. See `index/crates-provenance.json` for which
    crates.io dump they came from.
- Plurals and British spelling are folded (`arguments`/`argument`,
    `serialisation`/`serialization`), but there is **no fuzzy matching**. A
    misspelling is a dead end: `webscoket servr` returns NO MATCH.

## If you change awesome-rust.md

Run `cargo run` and commit the `index/` diff in the same commit, or
CI fails. Three checks guard it: every bullet is accounted for, the index is
fresh, and `selftest` passes.
