from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import re


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    message: str
    path: str | None = None

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class SpaceReport:
    root: str
    sdk: str | None
    findings: tuple[Finding, ...]

    @property
    def errors(self) -> int:
        return sum(item.severity == "error" for item in self.findings)

    @property
    def warnings(self) -> int:
        return sum(item.severity == "warning" for item in self.findings)

    @property
    def passed(self) -> bool:
        return self.errors == 0

    def to_dict(self) -> dict[str, object]:
        return {
            "root": self.root,
            "sdk": self.sdk,
            "passed": self.passed,
            "errors": self.errors,
            "warnings": self.warnings,
            "findings": [item.to_dict() for item in self.findings],
        }


def _front_matter(path: Path) -> tuple[dict[str, str], str | None]:
    if not path.exists():
        return {}, "missing"
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, "missing"
    end = next((index for index, line in enumerate(lines[1:], 1) if line.strip() == "---"), -1)
    if end == -1:
        return {}, "unclosed"
    metadata: dict[str, str] = {}
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*?)\s*$", line)
        if match:
            key, value = match.groups()
            metadata[key] = value.strip("'\"")
    return metadata, None


def _check_requirements(root: Path, findings: list[Finding]) -> None:
    requirements = root / "requirements.txt"
    if not requirements.exists():
        return

    seen: set[str] = set()
    for line_number, raw_line in enumerate(requirements.read_text(encoding="utf-8").splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        package = re.split(r"[<>=!~\s\[]", line, maxsplit=1)[0].casefold()
        if package in seen:
            findings.append(
                Finding("warning", "duplicate-dependency", f"Dependency '{package}' is declared more than once.", f"requirements.txt:{line_number}")
            )
        seen.add(package)
        if "==" not in line and " @ " not in line:
            findings.append(
                Finding(
                    "warning",
                    "unpinned-dependency",
                    f"Pin '{line}' for reproducible Space builds.",
                    f"requirements.txt:{line_number}",
                )
            )


def check_space(path: str | Path, *, large_file_mb: int = 10) -> SpaceReport:
    root = Path(path)
    findings: list[Finding] = []
    if not root.exists() or not root.is_dir():
        return SpaceReport(str(root), None, (Finding("error", "invalid-root", "Space root must be a directory."),))

    metadata, front_matter_error = _front_matter(root / "README.md")
    if front_matter_error == "missing":
        findings.append(Finding("error", "missing-space-metadata", "README.md must start with Space YAML metadata.", "README.md"))
    elif front_matter_error == "unclosed":
        findings.append(Finding("error", "unclosed-space-metadata", "Close README.md YAML metadata with ---.", "README.md"))

    sdk = metadata.get("sdk")
    if not sdk:
        findings.append(Finding("error", "missing-sdk", "Declare sdk in README.md metadata.", "README.md"))
    elif sdk not in {"gradio", "streamlit", "docker", "static"}:
        findings.append(Finding("error", "unknown-sdk", f"Unsupported sdk '{sdk}'.", "README.md"))

    for key in ("title", "emoji", "colorFrom", "colorTo"):
        if not metadata.get(key):
            findings.append(Finding("warning", f"missing-{key.lower()}", f"Add '{key}' to Space metadata.", "README.md"))

    app_file = metadata.get("app_file")
    if sdk in {"gradio", "streamlit"}:
        if not app_file:
            findings.append(Finding("error", "missing-app-file", "Declare app_file for this SDK.", "README.md"))
        elif not (root / app_file).is_file():
            findings.append(Finding("error", "app-file-not-found", f"Configured app_file '{app_file}' does not exist.", app_file))
    elif sdk == "docker" and not (root / "Dockerfile").is_file():
        findings.append(Finding("error", "missing-dockerfile", "Docker Spaces require a Dockerfile.", "Dockerfile"))

    if sdk in {"gradio", "streamlit"} and not (root / "requirements.txt").exists():
        findings.append(Finding("warning", "missing-requirements", "Add requirements.txt for reproducible installs.", "requirements.txt"))
    _check_requirements(root, findings)

    gitignore = root / ".gitignore"
    ignored = gitignore.read_text(encoding="utf-8") if gitignore.exists() else ""
    if ".env" not in ignored:
        findings.append(Finding("warning", "env-not-ignored", "Add .env to .gitignore.", ".gitignore"))

    sensitive_names = {".env", "id_rsa", "id_ed25519", "service-account.json"}
    for item in root.rglob("*"):
        if not item.is_file() or ".git" in item.parts:
            continue
        relative = item.relative_to(root).as_posix()
        if item.name in sensitive_names or item.suffix.casefold() in {".pem", ".key"}:
            findings.append(Finding("error", "sensitive-file", "Potential secret file should not be committed.", relative))
        if item.stat().st_size > large_file_mb * 1024 * 1024:
            findings.append(
                Finding(
                    "warning",
                    "large-file",
                    f"File exceeds {large_file_mb} MB; consider Git LFS or external storage.",
                    relative,
                )
            )

    return SpaceReport(str(root), sdk, tuple(findings))

