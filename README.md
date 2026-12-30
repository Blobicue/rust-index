# rust-index

**Two small tools that help you, or your AI agent, find the right Rust crate and
understand code you've never seen.** Python 3, nothing to install, and no network
needed after cloning.

```bash
git clone https://github.com/Blobicue/rust-index.git
cd rust-index
python graph.py use "parse a toml file"
```

If `python` isn't found, try `python3`, or `py` on Windows.

## What it can do

| You want to know | Command |
|---|---|
| Which crate fits my need, with working code | `python graph.py use "parse a toml file"` |
| Which crates to compare | `python tools/rustgraph.py ask "terminal ui"` |
| Which feature to turn on | `python tools/rustgraph.py features reqwest json` |
| What people build a crate together with | `python tools/rustgraph.py stack axum` |
| A starting set of crates | `python tools/rustgraph.py recipe web-service` |
| How to use a crate I already have | `python graph.py crate serde_json start` |
| What returns or takes a type, in any Rust or Go project | `python graph.py repo path/to/project returns http.Handler` |

Working code comes from the crates cargo has already downloaded to your computer.
For any other crate, you still get the recommendation.

## The two tools

**`tools/rustgraph.py` picks a crate.** It searches two sources, using download
counts, features and dependencies from crates.io:

- the <!-- listed -->2,116<!-- / --> projects in the
  [Awesome Rust](https://github.com/rust-unofficial/awesome-rust) list, which
  people chose by hand
- <!-- popular -->1,268<!-- / --> popular crates that aren't in that list, such as
  `serde` and `anyhow`, because at least 100 other projects use them directly

Every top result says which of the two it comes from. Crates with no release in
three years are marked `DORMANT`.

**`repograph/` explains code.** Point it at a Rust or Go project to look up
symbols, callers, types and examples. Rust doc examples are marked `VERIFIED`
only if the crate's own tests run them.

`graph.py` joins the two.

## How good is it?

These are measurements, and some of them are not flattering.

- **Read the top three, not just the first.** On 40 questions that were never
  used for tuning, the first result was right for 20. The top three included
  a right answer for 28, and the full results for 33.
- **`CONFIDENCE high` is rare.** It means a right answer is very likely in the
  top three. That was true all 17 times it appeared in 130 questions, though the
  first result was wrong in 4 of them. 90 of those questions were used to set
  the rule, so expect a little less in practice.
- **It matches words, not meaning.** If a question misses, try the words a
  crate's own description would use.
- **For finding things in code, `repograph` did no better than plain text
  search.** In a test with nine AI agents and 30 questions, agents with only
  `grep` got 29 right, and agents with `repograph` 27 or 28.
- **It does help with** verified examples, and with questions about types that a
  text search can't express, such as "what returns an `http.Handler`?"

Run `python tools/rustgraph.py eval` to repeat the first measurement. The
[repograph guide](repograph/README.md) covers the rest, including the ideas that
didn't work.

## Use it with an AI agent

Paste one of these into any agent:

- [AGENT-PROMPT.md](AGENT-PROMPT.md) for choosing crates
- [repograph/AGENT-PROMPT.md](repograph/AGENT-PROMPT.md) for reading code

Agents that read `AGENTS.md` by themselves find the [full reference](AGENTS.md)
when they open this folder.

## Update the data

The data is a snapshot: crates.io from <!-- crates-date -->December 30, 2026<!-- / -->,
and Awesome Rust from <!-- list-date -->December 30, 2026<!-- / -->. Once a month,
GitHub prepares an update that is checked before it's added.

To do it yourself, install Rust and run this. It downloads about 3 GB:

```bash
python tools/update.py
```

## License

- **The code and documentation:** [MIT](LICENSE-MIT) or
  [Apache 2.0](LICENSE-APACHE), whichever you prefer.
- **`awesome-rust.md`:** [CC0](LICENSE-CC0), from the Awesome Rust contributors.
  Thank you to everyone who maintains that list.
- **`index/`:** built from that list and from crates.io's public data. The short
  descriptions in it were written by each crate's authors.

This is an independent project. It isn't affiliated with Awesome Rust, crates.io
or the Rust Foundation.
