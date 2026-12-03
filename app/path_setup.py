"""
Ensure the repository root is importable for Streamlit entrypoints.

Streamlit adds the script's directory (``app/``) to ``sys.path``, not the repo
root, so ``import common`` fails unless we put the parent directory on the path.

Call ``ensure_repo_root()`` before importing ``common``, ``ranking``, etc.

Momo's ``streamlit_app.py`` has the same issue once it imports project packages;
coordinate before editing that file — either call this helper or use an
editable install / ``PYTHONPATH=.``.
"""

from __future__ import annotations

import sys
from pathlib import Path


def ensure_repo_root() -> Path:
    """Insert the repo root at the front of ``sys.path`` if needed."""
    root = Path(__file__).resolve().parents[1]
    root_str = str(root)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)
    return root
