"""Minimal environment checker for local development."""

from __future__ import annotations

import importlib
import platform
import shutil
import sys
from dataclasses import dataclass


MIN_PYTHON = (3, 11)
REQUIRED_MODULES = ["fastapi", "sqlalchemy", "pydantic", "httpx", "pytest"]
REQUIRED_BINARIES = ["python", "pip"]


@dataclass
class CheckResult:
    name: str
    ok: bool
    detail: str


def check_python() -> CheckResult:
    current = sys.version_info[:3]
    ok = current >= MIN_PYTHON
    return CheckResult(
        name="python_version",
        ok=ok,
        detail=f"current={current[0]}.{current[1]}.{current[2]}, required>={MIN_PYTHON[0]}.{MIN_PYTHON[1]}",
    )


def check_modules() -> list[CheckResult]:
    results: list[CheckResult] = []
    for mod in REQUIRED_MODULES:
        try:
            imported = importlib.import_module(mod)
            version = getattr(imported, "__version__", "unknown")
            results.append(CheckResult(name=f"module:{mod}", ok=True, detail=f"version={version}"))
        except Exception as exc:
            results.append(CheckResult(name=f"module:{mod}", ok=False, detail=str(exc)))
    return results


def check_binaries() -> list[CheckResult]:
    results: list[CheckResult] = []
    for cmd in REQUIRED_BINARIES:
        path = shutil.which(cmd)
        results.append(CheckResult(name=f"binary:{cmd}", ok=bool(path), detail=path or "not found"))
    return results


def main() -> int:
    print(f"Platform: {platform.platform()}")
    checks = [check_python(), *check_binaries(), *check_modules()]

    failed = 0
    for result in checks:
        icon = "✅" if result.ok else "❌"
        print(f"{icon} {result.name:20} {result.detail}")
        if not result.ok:
            failed += 1

    if failed:
        print("\nEnvironment check failed. Run `make setup` and retry.")
        return 1

    print("\nEnvironment check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
