from __future__ import annotations

import re
from pathlib import Path

PATTERNS = {
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "cloud_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "credential_assignment": re.compile(
        r"(?i)(?:password|secret|api[_-]?key|token)\s*[:=]\s*[\"'][^\"']{8,}[\"']"
    ),
}
SKIP = {".git", ".venv", ".mypy_cache", ".pytest_cache", ".ruff_cache", "__pycache__"}
findings = []
for path in Path(".").rglob("*"):
    if not path.is_file() or any(part in SKIP for part in path.parts):
        continue
    try:
        text = path.read_text()
    except UnicodeDecodeError:
        continue
    for name, pattern in PATTERNS.items():
        if pattern.search(text):
            findings.append(f"{path}: {name}")
if findings:
    raise SystemExit("Potential secrets found:\n" + "\n".join(findings))
print("Secret scan passed: no credential patterns found")
