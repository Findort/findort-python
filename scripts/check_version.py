"""Checks that the version is the same everywhere before a release.

    python scripts/check_version.py           pyproject.toml and findort.__version__
    python scripts/check_version.py v1.2.3    the same, plus the Git tag
"""

import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
pyproject = (root / "pyproject.toml").read_text(encoding="utf-8")
source = (root / "findort" / "__init__.py").read_text(encoding="utf-8")

m = re.search(r'^version = "([^"]+)"', pyproject, re.MULTILINE)
version = m.group(1) if m else None
m = re.search(r'^__version__ = "([^"]+)"', source, re.MULTILINE)
in_source = m.group(1) if m else None
tag = sys.argv[1].removeprefix("refs/tags/") if len(sys.argv) > 1 else ""

problems = []
if version is None:
    problems.append("no version in pyproject.toml")
elif not re.fullmatch(r"\d+\.\d+\.\d+((a|b|rc)\d+)?", version):
    problems.append(f"{version} is not a release version (1.2.3, 1.2.3rc1)")
if in_source != version:
    problems.append(f"findort/__init__.py has __version__ {in_source}, pyproject.toml has {version}")
if tag and tag != f"v{version}":
    problems.append(f"tag {tag} does not match pyproject.toml version {version} (expected v{version})")

for p in problems:
    print(f"✖ {p}", file=sys.stderr)
if problems:
    sys.exit(1)
print(f"✔ version {version}" + (f" matches {tag}" if tag else ""))
