#!/usr/bin/env python3
"""Run the standard Rust quality gate: rustfmt, clippy and tests.

Cross-platform (Windows / Linux / macOS), needs only Python 3.9+ and cargo.
Prints a compact summary at the end; full tool output is shown only when a
step fails (or with --verbose).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Result:
    label: str
    cmd: list[str]
    returncode: int
    seconds: float
    output: str = field(repr=False)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run rustfmt --check, clippy -D warnings and cargo test, then print a summary.",
    )
    parser.add_argument(
        "--manifest-path",
        help="Path to Cargo.toml (default: let cargo discover it from the current directory).",
    )
    parser.add_argument(
        "-p",
        "--package",
        action="append",
        default=[],
        metavar="NAME",
        help="Check only this package (repeatable, workspace member).",
    )
    parser.add_argument(
        "--features",
        help="Comma-separated feature list for clippy and tests (default: --all-features).",
    )
    parser.add_argument(
        "--default-features",
        action="store_true",
        help="Do not pass --all-features to clippy/tests (use the crate's defaults).",
    )
    parser.add_argument("--no-fmt", action="store_true", help="Skip cargo fmt.")
    parser.add_argument("--no-clippy", action="store_true", help="Skip cargo clippy.")
    parser.add_argument("--no-test", action="store_true", help="Skip cargo test.")
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Apply cargo fmt and cargo clippy --fix before running the checks.",
    )
    parser.add_argument("--offline", action="store_true", help="Pass --offline to cargo.")
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Show full output of every step, not only failures.",
    )
    return parser.parse_args(argv)


def build_env() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("CARGO_TERM_COLOR", "never")
    env.setdefault("CARGO_INCREMENTAL", "0")
    return env


def run_step(label: str, cmd: list[str], *, env: dict[str, str], verbose: bool) -> Result:
    print(f"\n==> {label}: {' '.join(cmd)}", flush=True)
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
    except OSError as exc:  # e.g. cargo disappeared between checks
        return Result(label, cmd, 127, time.perf_counter() - started, f"failed to start: {exc}")
    seconds = time.perf_counter() - started
    output = (proc.stdout or "").rstrip()

    if proc.returncode != 0:
        print(output)
    elif verbose:
        print(output)
    else:
        interesting = [
            line
            for line in output.splitlines()
            if line.startswith(("test result:", "   Doc-tests", "     Running", "error", "warning"))
        ]
        for line in interesting:
            print(line)

    status = "ok" if proc.returncode == 0 else f"FAILED (exit {proc.returncode})"
    print(f"<== {label}: {status} in {seconds:.1f}s", flush=True)
    return Result(label, cmd, proc.returncode, seconds, output)


def feature_args(args: argparse.Namespace) -> list[str]:
    if args.features:
        return ["--features", args.features]
    if args.default_features:
        return []
    return ["--all-features"]


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    cargo = shutil.which("cargo")
    if not cargo:
        print("error: `cargo` not found in PATH. Install Rust: https://rustup.rs", file=sys.stderr)
        return 2

    if args.manifest_path:
        manifest = Path(args.manifest_path)
        if manifest.is_dir():
            manifest = manifest / "Cargo.toml"
        if not manifest.is_file():
            print(f"error: manifest not found: {manifest}", file=sys.stderr)
            return 2
        common: list[str] = ["--manifest-path", str(manifest.resolve())]
    else:
        common = []

    for pkg in args.package:
        common += ["-p", pkg]
    if args.offline:
        common.append("--offline")

    feats = feature_args(args)
    env = build_env()
    results: list[Result] = []

    fmt_manifest = ["--manifest-path", str(Path(args.manifest_path).resolve())] if args.manifest_path else []
    fmt_scope = [arg for pkg in args.package for arg in ("-p", pkg)] or ["--all"]
    fmt_base = [cargo, "fmt"] + fmt_manifest + fmt_scope
    fmt_check = fmt_base + ["--", "--check"]
    fmt_fix = fmt_base

    clippy_check = [cargo, "clippy", "--all-targets"] + feats + common + ["--", "-D", "warnings"]
    clippy_fix = (
        [cargo, "clippy", "--fix", "--allow-dirty", "--allow-staged", "--all-targets"]
        + feats
        + common
    )
    test_cmd = [cargo, "test"] + feats + common

    if args.fix:
        # Best-effort write passes: their exit codes are not the final verdict, the checks below are.
        if not args.no_fmt:
            run_step("fmt (fix)", fmt_fix, env=env, verbose=args.verbose)
        if not args.no_clippy:
            run_step("clippy (fix)", clippy_fix, env=env, verbose=args.verbose)

    if not args.no_fmt:
        results.append(run_step("fmt", fmt_check, env=env, verbose=args.verbose))
    if not args.no_clippy:
        results.append(run_step("clippy", clippy_check, env=env, verbose=args.verbose))
    if not args.no_test:
        results.append(run_step("test", test_cmd, env=env, verbose=args.verbose))

    if not results:
        print("Nothing to do: every step was disabled.")
        return 0

    print("\n== Summary ==")
    width = max(len(r.label) for r in results)
    failed = 0
    for r in results:
        status = "ok  " if r.returncode == 0 else "FAIL"
        if r.returncode != 0:
            failed += 1
        print(f"  {r.label:<{width}}  {status}  {r.seconds:6.1f}s")

    if failed:
        names = ", ".join(r.label for r in results if r.returncode != 0)
        print(f"Result: FAILED ({names})")
        return 1
    print("Result: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
