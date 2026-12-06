#!/usr/bin/env python3
"""Type-checks and runs every Python example in README.md against the live API.

    THERUNDOWN_API_KEY=... python scripts/run_readme_examples.py [--only N] [--no-types]

Each `python` block is written to its own file, checked with mypy in strict mode, then run. The
key is read from the environment, passed to the examples through their environment and removed
from anything printed.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", type=int, help="run one example, counted from 1")
    parser.add_argument("--no-types", action="store_true", help="skip the mypy check")
    args = parser.parse_args()

    key = os.environ.get("THERUNDOWN_API_KEY")
    if not key:
        print("Set THERUNDOWN_API_KEY to run the README examples.", file=sys.stderr)
        return 2

    def scrub(text: str) -> str:
        return text.replace(key, "[redacted]")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    blocks = re.findall(r"```python\n(.*?)```", readme, flags=re.DOTALL)
    failed = 0
    with tempfile.TemporaryDirectory(prefix="therundown-readme-") as work:
        files = []
        for number, code in enumerate(blocks, start=1):
            path = Path(work) / f"example_{number}.py"
            path.write_text(code, encoding="utf-8")
            files.append(path)

        if not args.no_types:
            check = subprocess.run(
                [sys.executable, "-m", "mypy", "--strict", "--no-error-summary", *map(str, files)],
                capture_output=True,
                text=True,
                cwd=work,
            )
            if check.returncode != 0:
                print(scrub(check.stdout + check.stderr))
                print("The README examples do not type-check.")
                return 1
            print(f"{len(blocks)} examples type-check under mypy --strict.")

        env = {**os.environ, "THERUNDOWN_API_KEY": key, "MY_RUNDOWN_KEY": key}
        for number, path in enumerate(files, start=1):
            if args.only is not None and number != args.only:
                continue
            try:
                run = subprocess.run(
                    [sys.executable, str(path)],
                    capture_output=True,
                    text=True,
                    timeout=120,
                    env=env,
                    cwd=work,
                )
                ok, status = run.returncode == 0, str(run.returncode)
                output = scrub(run.stdout + run.stderr).rstrip()
            except subprocess.TimeoutExpired as error:
                ok, status = False, "timeout"
                output = scrub(str(error.stdout or "") + str(error.stderr or "")).rstrip()
            failed += 0 if ok else 1
            lines = output.split("\n") if output else []
            verdict = "ok" if ok else f"FAILED ({status})"
            print(f"\n--- example {number}: {verdict}, {len(lines)} lines of output")
            for line in lines[:12]:
                print(f"    {line[:160]}")
            if len(lines) > 12:
                print(f"    ... {len(lines) - 12} more lines")

    print("\nEvery README example ran." if failed == 0 else f"\n{failed} README examples failed.")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
