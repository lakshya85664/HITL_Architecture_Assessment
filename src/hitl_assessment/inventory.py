
"""Load and validate agent architecture inventories."""

import json
from pathlib import Path

from pydantic import ValidationError

from hitl_assessment.models import ArchitectureInventory


class InventoryLoadError(Exception):
    """Raised when an architecture inventory cannot be loaded."""


def load_inventory(path: str | Path) -> ArchitectureInventory:
    """Load an architecture JSON file and validate its structure."""

    inventory_path = Path(path)

    if not inventory_path.exists():
        raise InventoryLoadError(
            f"Architecture file not found: {inventory_path}"
        )

    if not inventory_path.is_file():
        raise InventoryLoadError(
            f"Architecture path is not a file: {inventory_path}"
        )

    try:
        raw_data = json.loads(
            inventory_path.read_text(encoding="utf-8")
        )
    except json.JSONDecodeError as exc:
        raise InventoryLoadError(
            f"Invalid JSON at line {exc.lineno}, column {exc.colno}"
        ) from exc
    except OSError as exc:
        raise InventoryLoadError(
            f"Unable to read architecture file: {exc}"
        ) from exc

    try:
        return ArchitectureInventory.model_validate(raw_data)
    except ValidationError as exc:
        raise InventoryLoadError(
            f"Architecture validation failed: {exc}"
        ) from exc
