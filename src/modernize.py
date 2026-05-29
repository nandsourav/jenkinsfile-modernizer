#!/usr/bin/env python3
"""jenkinsfile-modernizer — orchestrate the Claude skill to modernize a Jenkinsfile.

Usage:
    python modernize.py path/to/Jenkinsfile
"""
import sys
from pathlib import Path

def main():
    if len(sys.argv) < 2:
        print("Usage: python modernize.py <path-to-Jenkinsfile>")
        sys.exit(1)
    src = Path(sys.argv[1])
    if not src.exists():
        print(f"Not found: {src}")
        sys.exit(1)

    out_dir = src.parent / "out"
    out_dir.mkdir(exist_ok=True)
    print(f"[modernize] Invoking Claude skill `jenkinsfile-modernizer` on {src.name}...")
    # TODO: invoke Claude skill (via Claude Code SDK or HTTP API) and write outputs:
    #   out/Jenkinsfile.modern             (declarative pipeline equivalent)
    #   out/.github/workflows/ci.yml       (GitHub Actions equivalent)
    #   out/MIGRATION.md                   (rationale + gotchas)
    print(f"[modernize] Outputs would land in: {out_dir}/")

if __name__ == "__main__":
    main()
