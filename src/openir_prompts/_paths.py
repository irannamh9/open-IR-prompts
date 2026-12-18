"""Locate bundled or repository-level prompts/ and ontology/ directories cleanly."""

from __future__ import annotations

from pathlib import Path


def resolve_data_dir(subdir: str) -> Path:
    """Return path to `prompts` or `ontology` whether running from editable checkout or wheel."""
    pkg_dir = Path(__file__).resolve().parent
    # 1. Wheel-installed bundled location (via hatch force-include)
    wheel_candidate = pkg_dir / "data" / subdir
    if wheel_candidate.exists():
        return wheel_candidate

    # 2. Editable / GitHub repository root (src/openir_prompts -> repo_root)
    repo_candidate = pkg_dir.parent.parent / subdir
    if repo_candidate.exists():
        return repo_candidate

    raise FileNotFoundError(
        f"Could not locate '{subdir}' directory in wheel data ({wheel_candidate}) "
        f"or repository root ({repo_candidate})."
    )
