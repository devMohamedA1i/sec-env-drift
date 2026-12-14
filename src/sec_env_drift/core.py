"""Compare documented env keys against code and runtime configuration."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_REF_PATTERNS = [
    re.compile(r"process\.env\.([A-Za-z_][A-Za-z0-9_]*)"),
    re.compile(r"import\.meta\.env\.([A-Za-z_][A-Za-z0-9_]*)"),
    re.compile(r"os\.environ(?:\.get)?\s*\(\s*['\"]([A-Za-z_][A-Za-z0-9_]*)['\"]\s*\)"),
    re.compile(r"os\.getenv\(\s*['\"]([A-Za-z_][A-Za-z0-9_]*)['\"]\s*\)"),
    re.compile(r"environ\[['\"]([A-Za-z_][A-Za-z0-9_]*)['\"]\]"),
    re.compile(r"SettingsConfigDict\([^)]*env_prefix\s*=\s*['\"]([^'\"]+)['\"]"),
]
_EXTENSIONS = {".py", ".ts", ".tsx", ".js", ".jsx"}


@dataclass(frozen=True, slots=True)
class DriftReport:
    documented: tuple[str, ...]
    referenced: tuple[str, ...]
    runtime: tuple[str, ...]
    undocumented_references: tuple[str, ...]
    unused_documented: tuple[str, ...]
    missing_at_runtime: tuple[str, ...]
    extra_at_runtime: tuple[str, ...]

    @property
    def ok(self):
        return not self.undocumented_references and not self.missing_at_runtime

    def to_dict(self):
        return {
            "ok": self.ok,
            "documented": list(self.documented),
            "referenced": list(self.referenced),
            "runtime": list(self.runtime),
            "undocumented_references": list(self.undocumented_references),
            "unused_documented": list(self.unused_documented),
            "missing_at_runtime": list(self.missing_at_runtime),
            "extra_at_runtime": list(self.extra_at_runtime),
        }


def parse_env_file(path):
    values = {}
    if not path or not Path(path).exists():
        return values
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:]
        if "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def scan_references(source_dir):
    refs = set()
    prefixes = set()
    base = Path(source_dir)
    files = (
        [base]
        if base.is_file()
        else sorted(p for p in base.rglob("*") if p.is_file() and p.suffix in _EXTENSIONS)
    )
    for path in files:
        if ".venv" in path.parts or "node_modules" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in _REF_PATTERNS[:5]:
            refs.update(pattern.findall(text))
        for prefix in _REF_PATTERNS[5].findall(text):
            prefixes.add(prefix)
    return refs, prefixes


def compare(example_path=".env.example", source_dir=".", runtime=None, runtime_prefix=""):
    documented = set(parse_env_file(example_path))
    referenced, prefixes = scan_references(source_dir)
    runtime_keys = set(runtime or {})
    effective_refs = set(referenced)
    for key in documented:
        for prefix in prefixes:
            if key.startswith(prefix):
                effective_refs.add(key)
    runtime_effective = {
        k[len(runtime_prefix) :] if runtime_prefix and k.startswith(runtime_prefix) else k
        for k in runtime_keys
    }
    return DriftReport(
        documented=tuple(sorted(documented)),
        referenced=tuple(sorted(effective_refs)),
        runtime=tuple(sorted(runtime_keys)),
        undocumented_references=tuple(sorted(effective_refs - documented)),
        unused_documented=tuple(sorted(documented - effective_refs - runtime_effective)),
        missing_at_runtime=tuple(
            sorted((effective_refs | documented) - runtime_keys - runtime_effective)
        )
        if runtime is not None
        else (),
        extra_at_runtime=tuple(sorted(runtime_effective - documented))
        if runtime is not None
        else (),
    )
