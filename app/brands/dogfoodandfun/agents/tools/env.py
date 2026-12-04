"""Read the DogFoodAndFun brand .env without printing or exporting it."""

from __future__ import annotations

from pathlib import Path

BRAND_DIR = Path(__file__).resolve().parents[2]


def load_env(path: Path | None = None) -> dict[str, str]:
    """Parse KEY=VALUE lines. Missing file means an empty dict (dry run)."""
    env_file = path or BRAND_DIR / ".env"
    values: dict[str, str] = {}
    if not env_file.is_file():
        return values
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.removeprefix("export ").partition("=")
        values[key.strip()] = value.strip().strip("'\"")
    return values
