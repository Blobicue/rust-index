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

**`tools/rustgraph.py` picks a crate.** It searches the
[Awesome Rust](https://github.com/rust-unofficial/awesome-rust) list
(2,116 projects), together with download counts, features and dependencies from
crates.io. Every top result shows its line in the list, and crates with no
release in three years are marked `DORMANT`.

**`repograph/` explains code.** Point it at a Rust or Go project to look up
symbols, callers, types and examples. Rust doc examples are marked `VERIFIED`
only if the crate's own tests run them.

`graph.py` joins the two.

## How good is it?

These are measurements, and some of them are not flattering.

- **Read the top three, not just the first.** On 50 questions kept apart from
  tuning, the list can answer 44. For those, the first result was right
  59% of the time, and the top three included a right one 80% of the time.
- **The list has gaps.** Common crates such as `serde` and `anyhow` aren't in
  Awesome Rust, so they can't be recommended.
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

The data is a snapshot: crates.io from December 30, 2026, and Awesome Rust from
December 29, 2026.

1. Replace `awesome-rust.md` with the
   [current list](https://raw.githubusercontent.com/rust-unofficial/awesome-rust/main/README.md),
   then run `cargo run`.
2. Download the [crates.io data](https://static.crates.io/db-dump.tar.gz) (about
   3 GB), then run:

   ```bash
   python tools/crates_deps.py db-dump.tar.gz
   python tools/rustgraph.py dag --write
   python tools/rustgraph.py selftest
   ```

You only need Rust for the first step.

## License

- **The code and documentation:** [MIT](LICENSE-MIT) or
  [Apache 2.0](LICENSE-APACHE), whichever you prefer.
- **`awesome-rust.md`:** [CC0](LICENSE-CC0), from the Awesome Rust contributors.
  Thank you to everyone who maintains that list.
- **`index/`:** built from that list and from crates.io's public data.

This is an independent project. It isn't affiliated with Awesome Rust, crates.io
or the Rust Foundation.
