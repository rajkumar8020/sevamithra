import json
from pathlib import Path

from app.schemas.permission import PermissionRecord
from app.schemas.scheme import Scheme

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SCHEMES_DIR = REPO_ROOT / "data" / "schemes"
DEFAULT_PERMISSIONS_DIR = REPO_ROOT / "data" / "permissions"


def load_schemes(schemes_dir: Path = DEFAULT_SCHEMES_DIR) -> list[Scheme]:
    """Load and validate all scheme JSON records from the given directory."""
    if not schemes_dir.exists():
        return []

    schemes: list[Scheme] = []
    for file_path in sorted(schemes_dir.glob("*.json")):
        raw = json.loads(file_path.read_text(encoding="utf-8"))
        schemes.append(Scheme.model_validate(raw))
    return schemes


def load_scheme_map(schemes_dir: Path = DEFAULT_SCHEMES_DIR) -> dict[str, Scheme]:
    """Return a dict mapping scheme ID to validated Scheme."""
    return {scheme.id: scheme for scheme in load_schemes(schemes_dir)}


def load_permissions(
    permissions_dir: Path = DEFAULT_PERMISSIONS_DIR,
) -> list[PermissionRecord]:
    """Load and validate all permission JSON records from the given directory."""
    if not permissions_dir.exists():
        return []

    records: list[PermissionRecord] = []
    for file_path in sorted(permissions_dir.glob("*.json")):
        raw = json.loads(file_path.read_text(encoding="utf-8"))
        records.append(PermissionRecord.model_validate(raw))
    return records
