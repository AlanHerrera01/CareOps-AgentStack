"""Enforce the Clean Architecture dependency rule.

The build fails if the domain or application layers import frameworks, vendor
SDKs or outward layers.
"""

import ast
from pathlib import Path

import pytest

APP_ROOT = Path(__file__).resolve().parents[1] / "app"

FORBIDDEN_BY_LAYER: dict[str, set[str]] = {
    "domain": {
        "boto3",
        "botocore",
        "fastapi",
        "google",
        "httpx2",
        "pydantic",
        "pydantic_settings",
        "starlette",
        "uvicorn",
    },
    "application": {
        "boto3",
        "botocore",
        "fastapi",
        "google",
        "httpx2",
        "starlette",
        "uvicorn",
    },
}


def _imported_modules(path: Path) -> set[str]:
    """Return every module name imported by a Python file."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            modules.add(node.module)
    return modules


def _layer_files(layer: str) -> list[Path]:
    return sorted((APP_ROOT / layer).rglob("*.py"))


@pytest.mark.parametrize("layer", sorted(FORBIDDEN_BY_LAYER))
def test_inner_layers_do_not_import_frameworks_or_vendors(layer: str) -> None:
    forbidden = FORBIDDEN_BY_LAYER[layer]
    violations: list[str] = []

    for path in _layer_files(layer):
        roots = {module.split(".")[0] for module in _imported_modules(path)}
        leaked = sorted(roots & forbidden)
        if leaked:
            violations.append(f"{path.relative_to(APP_ROOT)} imports {leaked}")

    assert not violations, "Dependency rule violated:\n" + "\n".join(violations)


def test_domain_does_not_import_outward_layers() -> None:
    violations = [
        f"{path.relative_to(APP_ROOT)} imports {module}"
        for path in _layer_files("domain")
        for module in _imported_modules(path)
        if module.startswith(
            ("app.application", "app.infrastructure", "app.presentation", "app.core")
        )
    ]

    assert not violations, "Domain imports outward layers:\n" + "\n".join(violations)


def test_application_does_not_import_infrastructure_or_presentation() -> None:
    violations: list[str] = []

    for path in _layer_files("application"):
        for module in _imported_modules(path):
            if module.startswith(("app.infrastructure", "app.presentation")):
                violations.append(f"{path.relative_to(APP_ROOT)} imports {module}")

    assert not violations, "Application imports outward layers:\n" + "\n".join(violations)
