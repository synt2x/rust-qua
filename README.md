<div align="center">
  <img src="assets/banner.png" alt="rust-qua — orange and green banner" width="100%" />
</div>

<p align="center">
  <strong>English</strong> · <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=500&size=19&pause=1400&color=3DDC84&center=true&vCenter=true&width=820&lines=Write+%40rust-qua+in+the+prompt.+Get+Rust.;Reviewed.+Tested.+Clippy-clean.;Measured+before+it+is+called+fast." alt="Typing SVG" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Rust-1D211B?style=for-the-badge&logo=rust&logoColor=FF9D65" alt="Rust" />
  <img src="https://img.shields.io/badge/agents-OpenCode%20%7C%20Claude%20Code-1D211B?style=for-the-badge&logo=claude&logoColor=3DDC84" alt="OpenCode and Claude Code" />
  <img src="https://img.shields.io/badge/license-MIT-1D211B?style=for-the-badge&logo=opensourceinitiative&logoColor=3DDC84" alt="MIT" />
</p>

## { What it is }

**rust-qua** is a skill for coding agents that holds every Rust task to one bar: idiomatic code, typed errors, real tests, zero clippy warnings and measured performance.

Mention `@rust-qua` in a prompt and the result is **Rust only** — wherever you start from:

| You bring | What happens |
| :--- | :--- |
| **Just an idea** — `@rust-qua сделай CLI для заметок с SQLite` | A new Cargo project from scratch: typed errors, tests, clean `fmt`/`clippy`, a report of the commands actually run. |
| **An app in Python / JS / Go / C# / Java…** — `@rust-qua перепиши этот проект на Rust` | A full port to Rust: behavior, CLI/API and data formats preserved, parity tests against the original; no Python/Node wrapper left inside. |
| **Existing Rust code** — `@rust-qua посмотри, что я написал` | Review, tests, clippy/rustfmt or performance work under the same rules. |

It also works without a mention: any Rust code, `Cargo.toml`, clippy warning, failing test or performance question triggers it.

## { What's inside }

| File | Role |
| :--- | :--- |
| [`skills/rust-qua/SKILL.md`](skills/rust-qua/SKILL.md) | Routing, `@rust-qua` mode, core rules |
| [`references/build.md`](skills/rust-qua/references/build.md) | New Rust code: layout, crates, CLI / HTTP / DB / config templates, checklist |
| [`references/rewrite.md`](skills/rust-qua/references/rewrite.md) | Rewriting an app from Python / JS / Go / C# / Java to Rust: inventory, golden behavior, crate mapping, parity tests |
| [`references/review.md`](skills/rust-qua/references/review.md) | Review checklist, Rust traps, compiler errors, report template |
| [`references/tests.md`](skills/rust-qua/references/tests.md) | Unit / integration / async / property / snapshot tests, isolation |
| [`references/clippy.md`](skills/rust-qua/references/clippy.md) | Flags, common lints and real fixes |
| [`references/perf.md`](skills/rust-qua/references/perf.md) | Measurement, profiling, optimization catalog |
| [`scripts/rust_check.py`](skills/rust-qua/scripts/rust_check.py) | `fmt` + `clippy` + `test` in one run with a compact summary |

`SKILL.md` is deliberately short: details live in `references/` and are loaded only for the task at hand.

## { How it works }

1. **`@rust-qua` = Rust only.** The result is written in Rust on Cargo and follows the skill's rules. From an idea — a new Rust app; from another language — a port to Rust with parity tests; never a wrapper around the old code and never a different language because it is "shorter".
2. **Facts first.** No "compiles", "passes" or "faster" without the command actually run in this project.
3. **Review «посмотри, что я написал».** Diff plus surrounding code plus real checks; findings ranked `critical` / `major` / `minor` / `nit` with `path:line`, a failure scenario and a minimal fix.
4. **Tests.** Behaviour and boundaries, not implementation; a bug starts with a failing test.
5. **Clippy and fmt.** `cargo clippy --all-targets --all-features -- -D warnings`; `#[allow(...)]` only targeted and with a reason.
6. **Performance.** Release build, benchmark or profile first, same measurement after.

## { Install }

### Skills CLI

Node.js **22.20+**, nothing else:

```bash
npx skills add synt2x/rust-qua -g -a opencode
```

For Claude Code:

```bash
npx skills add synt2x/rust-qua -g -a claude-code
```

Both at once:

```bash
npx skills add synt2x/rust-qua -g -a opencode claude-code
```

Drop `-g` to install into the current project instead of globally.

### By hand

Copy [`skills/rust-qua`](skills/rust-qua) into the skills directory of your agent:

```powershell
$src = ".\skills\rust-qua"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.agents\skills\rust-qua"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.config\opencode\skills\rust-qua"
Copy-Item -Recurse -Force $src "$env:USERPROFILE\.claude\skills\rust-qua"
```

| Agent | Directory |
| :--- | :--- |
| OpenCode | `~/.agents/skills/` or `~/.config/opencode/skills/` |
| Claude Code | `~/.claude/skills/` |

### Claude Code plugin

```bash
/plugin marketplace add synt2x/rust-qua
/plugin install rust-qua@rust-qua
```

## { Quality gate }

```bash
cargo fmt --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test

# all at once (Python 3.9+ and cargo in PATH)
python skills/rust-qua/scripts/rust_check.py
python skills/rust-qua/scripts/rust_check.py -p my-crate --default-features
python skills/rust-qua/scripts/rust_check.py --fix
```

`rust_check.py` runs from the crate or workspace root, prints full output only for failed steps and ends with a summary table.

## { Status }

Draft: rules, references and script are in place, the script is smoke-tested on success and failure paths. The `skill-creator` eval loop (with/without skill on test prompts) has not been run yet.

## { License }

MIT — see [LICENSE](LICENSE).

---

<p align="center">
  <sub>{ Written in Rust, checked in Rust. Issues and ideas are welcome. }</sub>
</p>
